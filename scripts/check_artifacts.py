#!/usr/bin/env python3
"""Check current and archived exports without Fusion or modifying meshes."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct

CAD = Path(__file__).resolve().parents[1] / 'cad'


def check_mesh(path):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    assert len(data) == 84 + 50 * count, f'{path.name}: invalid binary STL length'
    edges = defaultdict(list)
    volume = 0
    for index in range(count):
        face = struct.unpack_from('<12fH', data, 84 + 50 * index)
        a, b, c = vertices = [tuple(round(v, 5) for v in face[j:j+3]) for j in (3, 6, 9)]
        assert len(set(vertices)) == 3, f'{path.name}: degenerate face'
        for j in range(3):
            first, second = vertices[j], vertices[(j+1) % 3]
            edges[tuple(sorted((first, second)))].append((index, first < second))
        volume += (a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
    adjacent = [[] for _ in range(count)]
    for uses in edges.values():
        assert len(uses) == 2 and uses[0][1] != uses[1][1], f'{path.name}: nonmanifold/inconsistent edge'
        first, second = uses[0][0], uses[1][0]
        adjacent[first].append(second)
        adjacent[second].append(first)
    unseen = set(range(count))
    queue = [unseen.pop()]
    while queue:
        for face in adjacent[queue.pop()]:
            if face in unseen:
                unseen.remove(face)
                queue.append(face)
    assert not unseen, f'{path.name}: disconnected mesh'
    assert volume > 0, f'{path.name}: nonpositive volume'


def check_revision(revision):
    base = CAD / revision
    manifest = json.loads((base / 'manifest-sha256.json').read_text())
    actual = {str(p.relative_to(base)) for p in base.rglob('*')
              if p.is_file() and p.name != 'manifest-sha256.json'}
    assert actual == set(manifest), f'{revision}: manifest file set differs'
    for name, expected in manifest.items():
        assert hashlib.sha256((base / name).read_bytes()).hexdigest() == expected, f'Changed export: {name}'
    report = json.loads((base / 'validation.json').read_text())
    expected_installed = 13 if revision in ('v16','v17','v18','v19') else (9 if revision in ('v13','v14','v15') else (10 if revision in ('v11', 'v12') else 3))
    assert report['installed_print_count'] == expected_installed and not report['health_warnings'] and not report['interference']
    assert report['camera_direction'] == [0, 0, -1]
    if revision == 'v10':
        hardware = json.loads((base / 'hardware.json').read_text())
        assert report['heat_set_inserts'] == 0 and report['nuts'] == 0
        assert hardware['inserts'] == [] and hardware['nuts'] == []
        for name, diameter in [('Pi', 2.1), ('camera', 1.7)]:
            faces = report['pilot_cylinder_checks'][name]
            assert len(faces) == 4 and all(f['diameter_mm'] == diameter for f in faces)
    if revision in ('v11', 'v12'):
        hardware = json.loads((base / 'hardware.json').read_text())
        assert report['unique_print_count'] == 7 and not report['open_pose_interference']
        assert report['heat_set_inserts'] == 0 and report['nuts'] == 8
        assert report['coupon_files'] == [] and hardware['inserts'] == []
        assert sum(p['quantity'] for p in report['parts']) == 10
        assert report['fastener_stack_mm']['M3_screw_length'] == 10
        assert report['fastener_stack_mm']['M3_tip_recess_above_jaw_bottom'] > 0
        cable = json.loads((base / 'cable-clearance.json').read_text())
        assert not cable['interference'] and cable['route_is_external']
        assert cable['pi_lower_housing_clearance_mm'] >= 1
        assert cable['power_route_including_housings_mm'] < 480
        assert cable['model_builder_sha256'] == hashlib.sha256(
            (CAD/f'scripts/build_clamped_{revision}.py').read_bytes()).hexdigest()
        for name, diameter in [('Pi', 2.1), ('camera', 1.7)]:
            faces = report['pilot_cylinder_checks'][name]
            assert len(faces) == 4 and all(f['diameter_mm'] == diameter for f in faces)
    if revision == 'v12':
        cleanup = json.loads((base/'cleanup-validation.json').read_text())
        assert hardware['revision'] == 'v12'
        assert len(cleanup['native_volume_probes']) == 16
        assert all(p['passed'] for p in cleanup['native_volume_probes'])
        assert cleanup['strap_slot_dimensions_mm'] == [12, 2.2]
        assert cleanup['strap_model_count'] == 2
        assert cleanup['guard_print_orientation'] == 'open rim down'
        assert all(abs(a-45) < 1e-5 for a in cleanup['guard_conical_half_angles_deg'])
        meshes = json.loads((base/'mesh-validation.json').read_text())
        guard = next(p for p in meshes if p['file'].startswith('03-'))
        assert guard['size_mm'] == [47.6, 47.6, 30.3]
    if revision in ('v13','v14','v15'):
        assert report['unique_print_count'] == 7 and report['reference_geometry_preserved']
        assert len(report['intentional_friction_contacts']) == (2 if revision == 'v13' else 1)
        assert report['friction_interference_mm'] == (.05 if revision == 'v13' else .1) and not report['friction_force_physically_verified']
        assert len(report['motion_checks']) == (12 if revision=='v19' else 11) and all(not t['interference'] for t in report['motion_checks'])
        assert report['frame_mm'] == {'A':51,'B':27,'C':27,'D':34,'E':59}
        assert sum(p['quantity'] for p in report['parts']) == 9
        assert report['printed_snaps'] == report['printed_threads'] == 0 and not report['coupon_files']
        assert report['knob_access_width_mm'] == 52 and report['knob_radial_clearance_mm'] == 13.5
        assert report['finger_access_probe_count'] == 4 and not report['finger_access_interference']
        if revision == 'v15':
            assert report['M3x8_sets'] == 11 and report['M2x6_screws'] == 4 and report['M5x30_knobs_and_inserts'] == 2
            assert report['heat_set_insert_count'] == 17 and report['loose_nuts'] == 0
            assert len(report['intentional_heatset_contacts']) == 17
        else:
            assert report['M3x10_sets'] == 11 and report['M2x10_sets'] == 4 and report['M5x30_knobs_and_nuts'] == 2
        assert len(report['pi_pin_checks']) == 4 and all(p == {'diameter_mm':2.35,'length_mm':(2 if revision == 'v13' else 1.8)} for p in report['pi_pin_checks'])
        source = {'v13':'build_sliding_v13.py', 'v14':'build_printable_v14.py', 'v15':'build_heatsets_v15.py'}[revision]
        source_hash = hashlib.sha256((CAD/'scripts'/source).read_bytes()).hexdigest()
        assert report['model_builder_sha256'] == source_hash
        cable = json.loads((base/'cable-clearance.json').read_text())
        assert not cable['route_is_external'] and not cable['interference'] and not cable['ribbon_groove_interference']
        assert cable['supplied_lead_mm'] == 185 and cable['model_builder_sha256'] == source_hash
        assert all(not r['interference'] and r['remaining_of_185mm_mm']>0 for r in cable['exit_height_scenarios'])
        refs = json.loads((base/'reference-preservation.json').read_text())
        assert len(refs) == 3 and all(abs(r['original_volume_cm3']-r['final_volume_cm3'])<1e-7 for r in refs)
        meshes = json.loads((base/'mesh-validation.json').read_text())
        assert len(meshes) == 7 and all(p['connected_components'] == 1 and p['closed_manifold'] for p in meshes)
        assert not report['physical_fit_tested']
    if revision in ('v14','v15'):
        panel = json.loads((base/'panel-thickness-check.json').read_text())
        assert panel['front_panel_main_thickness_mm'] == 4 and panel['front_panel_camera_relief_thickness_mm'] == 2.6
        slices = json.loads((base/'slicer-validation.json').read_text())
        assert slices['installed_objects'] == 9 and len(slices['parts']) == 7
        for part in slices['parts']:
            assert part['slicer_return_code'] == 0 and not part['warning_message'] and part['fits_shared_300x320_area']
            assert hashlib.sha256((base/part['project']).read_bytes()).hexdigest() == part['project_sha256']
        assert not slices['physical_fit_or_warp_tested'] and not slices['ready_to_send_to_printer']
    if revision == 'v15':
        inserts = json.loads((base/'heatset-validation.json').read_text())
        hardware = json.loads((base/'hardware.json').read_text())
        assert inserts['insert_count'] == 17 and inserts['loose_nuts'] == hardware['loose_nuts'] == 0
        assert inserts['insert_counts'] == {'M2':4, 'M3':11, 'M5':2}
        assert len(inserts['insert_checks']) == len(inserts['installation_tip_checks']) == 17
        assert all(p['knurl_overlap_mm3'] > 0 for p in inserts['insert_checks'])
        assert all(p['interference_mm3'] == 0 for p in inserts['installation_tip_checks'])
        assert all(p['thread_engagement_mm'] > 0 and p['pilot_tip_space_mm'] > 0 for p in inserts['screw_stacks'])
        assert sum(p['quantity'] for p in hardware['heat_set_inserts']) == 17
        assert all(p['pilot_depth_mm'] >= p['length_mm'] + 1 for p in hardware['heat_set_inserts'])
        assert not inserts['physical_pullout_or_creep_tested'] and not inserts['melt_flow_simulated']
    if revision in ('v16','v17','v18','v19'):
        assert report['unique_print_count'] == 11 and report['black_installed_prints'] == 9 and report['yellow_logo_bodies'] == 4
        assert sum(p['quantity'] for p in report['parts']) == 13
        assert len(report['motion_checks']) == (12 if revision=='v19' else 11) and all(not m['interference'] for m in report['motion_checks'])
        assert report['frame_mm'] == {'A':51,'B':27,'C':27,'D':34,'E':59}
        assert report['width_mm'] == 168 and report['glass_side_common_plane_y_mm'] == 58.4
        assert report['M3_through_bore_mm'] == 4.7 and report['M3_insert_outside_diameter_unspecified']
        assert not report['external_dome'] and report['camera_internal_spherical_radius_mm'] == 31.2
        assert report['pi_fasteners'] == 'M2.5 x 10'
        builder = 'build_serviceable_v19.py' if revision=='v19' else f'build_compact_{revision}.py'
        assert report['model_builder_sha256'] == hashlib.sha256((CAD/'scripts'/builder).read_bytes()).hexdigest()
        assert all(len(v) >= 2 and all(abs(a-45)<1e-5 for a in v) for v in report['rail_face_angles_deg'].values())
        heatsets = json.loads((base/'heatset-validation.json').read_text())
        assert heatsets['insert_count'] == 21 and heatsets['through_holes']
        assert len(heatsets['checks']) == 21
        assert all(c['through_bore_interference_mm3'] < 1e-4 and c['installation_tip_interference_mm3'] < 1e-4 for c in heatsets['checks'])
        assert len(report['intentional_insert_contacts']) == 10 and not report['finger_access_interference']
        cable = json.loads((base/'cable-clearance.json').read_text())
        assert cable['supplied_lead_mm'] == 185 and not cable['route_is_external']
        assert len(cable['scenarios']) == 3 and all(not c['interference'] and c['remaining_of_185mm_mm'] > 0 for c in cable['scenarios'])
        meshes = json.loads((base/'mesh-validation.json').read_text())
        assert len(meshes) == 11 and all(m['closed_manifold'] and m['connected_components'] == 1 for m in meshes)
        by_id = {m['id']:m for m in meshes}
        for key,parent in [('F1','01'),('F2','01'),('R1','02'),('R2','02')]:
            assert by_id[key]['shared_origin_mm'] == by_id[parent]['shared_origin_mm']
            assert abs(by_id[key]['mesh_min_mm'][2]) < 1e-4
        slices = json.loads((base/'slicer-validation.json').read_text())
        assert slices['installed_objects'] == 9 and slices['installed_material_bodies'] == 13 and len(slices['parts']) == 7
        geometry = json.loads((base/'slicer-geometry-validation.json').read_text())
        assert len(geometry) == 7 and all(p['relative_logo_positions_match'] and p['vertex_tolerance_mm'] == .001 for p in geometry)
        for part in slices['parts']:
            assert part['slicer_return_code'] == 0 and not part['warning_message'] and part['fits_shared_300x320_area']
            assert hashlib.sha256((base/part['project']).read_bytes()).hexdigest() == part['project_sha256']
            if part['part_id'] in ('01','02'):
                assert sorted(p['filament'] for p in part['model_material_parts']) == [1,2,2]
            if part['part_id'] in ('02','03','05','06'):
                assert part['support_extrusion_cm3'] == 0
        assert not report['physical_fit_tested'] and not slices['physical_fit_or_warp_tested'] and not slices['ready_to_send_to_printer']
        if revision in ('v17','v18','v19'):
            assert not report['rail_side_notches'] and report['full_triangular_rails']
            assert report['filled_camera_base_height_mm'] == 34 and report['Pi_tray_M3_screw_length_mm'] == 16
            shape = json.loads((base/'rail-base-validation.json').read_text())
            assert len(shape) == 21
            assert all(abs(p['material_volume_mm3']-.008)<1e-5 for p in shape if p['test']=='continuous triangular rail')
            hardware = json.loads((base/'hardware.json').read_text())
            assert hardware['screws']['M3x10_socket']==9 and hardware['screws']['M3x16_socket']==2
    if revision == 'v19':
        assert report['rear_facing_carrier_fasteners'] and report['bench_assembled_electronics_carrier']
        tools = json.loads((base/'tool-access-validation.json').read_text())
        assert len(tools)==29 and all(not t['interference'] for t in tools)
        layout = json.loads((base/'layout.json').read_text())
        assert layout['carrier_mount_centers_xz_mm'] == [[18,101],[150,101]]
        ribbon = json.loads((base/'ribbon-service-budget.json').read_text())
        assert ribbon['user_ribbon_length_mm']==290 and ribbon['connected_service_travel_mm']==70
        assert all(p['remaining_of_290_mm']>0 for p in ribbon['scenarios'])
        assert layout['source_archive_sha256'] == hashlib.sha256((CAD/'v18/attendance-camera-v18.f3d').read_bytes()).hexdigest()
        chamfer = json.loads((base/'chamfer-validation.json').read_text())
        assert chamfer['front_chamfer_mm']==3 and chamfer['side_cutout_chamfer_mm']==.5
    if revision == 'v18':
        chamfer = json.loads((base/'chamfer-validation.json').read_text())
        assert chamfer['front_chamfer_mm'] == 3 and chamfer['side_cutout_chamfer_mm'] == .5
        assert [(c['edge_count'], c['distance_mm'], c['angle_deg']) for c in chamfer['chamfers']] == [(8,3,45),(12,.5,45)]
        assert all(c['removed_volume_mm3'] > 0 for c in chamfer['chamfers'])
        assert chamfer['glass_datum_rails_holes_mounts_preserved']
        assert chamfer['source_archive_sha256'] == hashlib.sha256((CAD/'v17/attendance-camera-v17.f3d').read_bytes()).hexdigest()
    paths = sorted((base / 'stl').glob('*.stl'))
    expected_meshes = 11 if revision in ('v16','v17','v18','v19') else (7 if revision in ('v11', 'v12', 'v13', 'v14', 'v15') else 5)
    assert len(paths) == expected_meshes
    for path in paths:
        check_mesh(path)
    print(f'{revision} manifest and {expected_meshes} connected, closed, consistently wound meshes passed.')


def check_project(base, project, data):
    assert hashlib.sha256(project.read_bytes()).hexdigest() == data['project_sha256'], project
    for part in data['parts']:
        mesh = base / 'stl' / (part['name'] + '.stl')
        assert hashlib.sha256(mesh.read_bytes()).hexdigest() == part['stl_sha256'], mesh


def check_recent_exports(revision):
    base = CAD / revision
    if int(revision[1:]) <= 26:
        manifest = json.loads((base / 'manifest.json').read_text())
        assert manifest['revision'] == revision
        for name, expected in manifest['files'].items():
            assert hashlib.sha256((base / name).read_bytes()).hexdigest() == expected, base / name
        print(f'{revision} export hashes passed.')
        return
    plates = json.loads((base / 'slicer-geometry-validation.json').read_text())
    checked = set()
    for plate in plates:
        project, = (base / 'slicer' / plate['plate']).glob('*.3mf')
        check_project(base, project, plate)
        checked.update(part['name'] for part in plate['parts'])
    assert checked == {p.stem for p in (base / 'stl').glob('*.stl')}
    if revision == 'v29':
        speed = base / 'slicer' / 'A1-Speed'
        check_project(base, speed / 'attendance-v29-A1-Mini-Speed.3mf',
                      json.loads((speed / 'validation.json').read_text()))
    print(f'{revision} project and mesh hashes passed.')


def main():
    for revision in ['v9', 'v10', 'v11', 'v12', 'v13', 'v14', 'v15', 'v16', 'v17', 'v18', 'v19']:
        check_revision(revision)
    for number in range(20, 30):
        check_recent_exports(f'v{number}')


if __name__ == '__main__':
    main()

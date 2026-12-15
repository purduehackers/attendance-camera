"""Conservative ribbon-length budget; does not simulate a deformable FFC."""
from pathlib import Path
import json,math
from v13_geometry import filleted_path
OUT=Path(__file__).resolve().parents[1]/'v19'
scenarios=[]
fixed=filleted_path([[84,-22,-35],[84,-10.2,-28],[84,-10.2,88.5]],4)
for travel in (0,35,70):
    connector=[96.5,2.9+travel,143.8]
    upper=filleted_path([[84,-10.2,88.5],[84,-10.2,108.5],[96.5,connector[1]-20,143.8],connector],8)
    length=sum(math.dist(a,b) for path in (fixed,upper) for a,b in zip(path,path[1:]))
    required=length+20+15
    assert required<290
    scenarios.append(dict(carrier_travel_mm=travel,centerline_length_mm=round(length,2),connector_end_allowance_mm=20,routing_allowance_mm=15,total_budget_mm=round(required,2),remaining_of_290_mm=round(290-required,2),pi_connector_position_mm=connector,connector_beyond_case_rear_mm=round(connector[1]-58.4,2)))
report=dict(revision='v19',user_ribbon_length_mm=290,connected_service_travel_mm=70,disconnect_before_further_withdrawal=True,scenarios=scenarios,pi_connector_source='https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf',pi_connector_position_note='Approximate CSI connector center inferred from official 46.5 x 11.5 mm drawing position and 5.5 mm height, transformed into the assembly; not vendor connector CAD.',camera_endpoint_note='Uses the existing modeled camera groove entrance; actual connector and stiffener lengths are covered by an allowance, not measured.',physical_route_validated=False,flat_ribbon_twist_and_latch_not_simulated=True,slack_storage='Keep a broad loose bend in the open space in front of the Pi, clear of the runners, mounting screws and lid rails.')
(OUT/'ribbon-service-budget.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))

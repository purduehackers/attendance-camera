import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'src' / 'render_config.py'
spec = importlib.util.spec_from_file_location('render_config', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ConfigurationTests(unittest.TestCase):
    def test_rejects_non_tailnet_bindings(self):
        for address in ('0.0.0.0', '127.0.0.1', '192.168.1.2', '8.8.8.8', '::', '100.63.255.255', '100.128.0.0'):
            with self.subTest(address=address), self.assertRaises(ValueError):
                module.render(address, 'camera')

    def test_rejects_service_unit_injection(self):
        for user in ('camera\nExecStart=/bin/sh', '../root', 'camera;id', ''):
            with self.subTest(user=user), self.assertRaises(ValueError):
                module.render('100.64.0.2', user)

    def test_direct_rtsp_preserves_ipv4_preview_and_tunnel(self):
        pi = 'fd7a:115c:a1e0::1'
        server = 'fd7a:115c:a1e0::2'
        files = module.render('100.64.0.2', 'camera', pi, server)
        config = files['mediamtx.yml']
        self.assertIn(f'rtspAddress: "[{pi}]:8554"', config)
        self.assertIn(f'ips: [100.64.0.0/10, "{server}/128", "{pi}/128"]', config)
        self.assertIn('rtspTransports: [tcp]', config)
        self.assertIn('webrtcAddress: 100.64.0.2:8889', config)
        self.assertIn(f' {pi}/', files['camera-feed.service'])
        self.assertIn('ListenStream=100.64.0.2:8554', files['camera-rtsp4.socket'])
        self.assertIn('IPAddressAllow=100.64.0.0/10', files['camera-rtsp4.socket'])
        self.assertIn(f'[{pi}]:8554', files['camera-rtsp4.service'])
        self.assertTrue(all('__' not in value for value in files.values()))
        for bad in (None, '::', '::1', pi, '2001:db8::2', '100.64.0.1', server + '/48', server + '%eth0'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                module.render('100.64.0.2', 'camera', pi, bad)
        self.assertEqual(len(module.render('100.64.0.2', 'camera')), 2)

    def test_capture_profiles_use_real_camera_zero_modes(self):
        modes = """Available cameras
0 : ov5647 [2592x1944]
    Modes: 'SGBRG10_CSI2P' : 640x480 [58.92 fps - (16, 0)/2560x1920 crop]
                              1296x972 [46.34 fps - (0, 0)/2592x1944 crop]
                              1920x1080 [32.81 fps - (348, 434)/1928x1080 crop]
1 : other [3280x2464]
    Modes: 'SRGGB10_CSI2P' : 1280x720 [120 fps - (0, 0)/1280x720 crop]"""
        for profile, width, height, fps, sensor in (
            ('fast-720p', 1280, 720, 46, '1296:972'),
            ('fastest', 640, 360, 58, '640:480'),
        ):
            config = module.render('100.64.0.2', 'camera', profile=profile, modes=modes)['mediamtx.yml']
            for key, expected in [('Width', width), ('Height', height), ('FPS', fps), ('IDRPeriod', fps)]:
                self.assertIn(f'    rpiCamera{key}: {expected}\n', config)
            self.assertIn(f'rpiCameraMode: "{sensor}"', config)
            self.assertNotIn('__', config)
        fast = modes.replace('58.92', '92.8').replace('46.34', '60.1')
        self.assertEqual(module.camera_profile('fastest', fast)[:3], (1280, 720, 60))
        for bad in (None, '', '1 : other\n1280x720 [120 fps]', modes.replace('46.34', '29.97').replace('32.81', '30')):
            with self.subTest(modes=bad), self.assertRaises(ValueError):
                module.camera_profile('fast-720p', bad)

    def test_private_read_only_feed(self):
        files = module.render('100.64.0.2', 'camera')
        config = files['mediamtx.yml']
        for binding in ('rtspAddress: 100.64.0.2:8554', 'webrtcAddress: 100.64.0.2:8889', 'webrtcLocalUDPAddress: 100.64.0.2:8189', 'webrtcLocalTCPAddress: 100.64.0.2:8189'):
            self.assertIn(binding, config)
        self.assertIn('ips: [100.64.0.0/10]', config)
        self.assertIn('action: read', config)
        self.assertNotIn('action: publish', config)
        self.assertIn('record: false', config)
        self.assertIn('rpiCameraCodec: hardwareH264', config)
        self.assertIn('rpiCameraFPS: 30', config)
        self.assertIn('rpiCameraWidth: 1920', config)
        self.assertNotIn('rpiCameraMode', config)
        self.assertIn('User=camera', files['camera-feed.service'])
        self.assertIn('100.64.0.2/', files['camera-feed.service'])
        self.assertTrue(all('__TAILSCALE_IP__' not in value and '__SERVICE_USER__' not in value for value in files.values()))


class VGASwitchTests(unittest.TestCase):
    modes = """0 : ov5647 [2592x1944]
        Modes: 'SGBRG10_CSI2P' : 640x480 [90.12 fps - (16, 0)/2560x1920 crop]
                                  1296x972 [46.34 fps - (0, 0)/2592x1944 crop]
1 : another
        Modes: 640x480 [120 fps]"""

    @classmethod
    def setUpClass(cls):
        from unittest.mock import patch
        import sys
        switch_spec = importlib.util.spec_from_file_location('switch_profile', path.with_name('switch_profile.py'))
        cls.tool = importlib.util.module_from_spec(switch_spec)
        with patch.dict(sys.modules, render_config=module):
            switch_spec.loader.exec_module(cls.tool)

    def test_vga_requires_a_supported_mode_on_camera_zero(self):
        for modes in (None, '', self.modes.replace('640x480', '640x360'),
                      self.modes.replace('90.12', '89.99'), self.modes.replace('90.12', '58.92')):
            with self.assertRaises(ValueError):
                module.camera_profile('vga90', modes)
        self.assertEqual(module.camera_profile('vga-max', self.modes.replace('90.12', '58.92'))[:3],
                         (640, 480, 58))

    def test_vga_preserves_network_and_round_trips(self):
        for extra in ((), ('fd7a:115c:a1e0::1', 'fd7a:115c:a1e0::2')):
            original = module.render('100.64.0.2', 'camera', *extra)['mediamtx.yml']
            updated, url, dims = self.tool.plan(original, 'vga90', self.modes)
            self.assertEqual(dims, (640, 480, 90))
            self.assertIn('rpiCameraIDRPeriod: 90\n', updated)
            self.assertIn('rpiCameraMode: "640:480"', updated)
            self.assertIn('[fd7a:115c:a1e0::1]' if extra else '100.64.0.2', url)
            self.assertEqual(updated, module.render('100.64.0.2', 'camera', *extra,
                             profile='vga90', modes=self.modes)['mediamtx.yml'])
            self.assertEqual(self.tool.plan(updated, '1080p30', None)[0], original)

    def test_probe_checks_actual_packet_timestamps_and_dimensions(self):
        data = {'streams': [{'width': 640, 'height': 480}],
                'packets': [{'pts_time': i / 90} for i in range(540)]}
        self.assertAlmostEqual(self.tool.verify(data, (640, 480, 90)), 90)
        for bad in ((1280, 720, 90), (640, 480, 60)):
            with self.assertRaises(ValueError):
                self.tool.verify(data, bad)
        data['packets'][10]['pts_time'] = 0
        with self.assertRaises(ValueError):
            self.tool.verify(data, (640, 480, 90))

    def test_failed_verification_restores_config_and_tunnel(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        old = module.render('100.64.0.2', 'camera')['mediamtx.yml']
        with TemporaryDirectory() as tmp:
            config = Path(tmp) / 'mediamtx.yml'
            config.write_text(old)
            with (patch.object(self.tool, 'active', side_effect=[True, False, True]),
                  patch.object(self.tool.shutil, 'which', return_value='/usr/bin/ffprobe'),
                  patch.object(self.tool.subprocess, 'run') as run,
                  patch.object(self.tool, 'probe', side_effect=ValueError('bad rate')),
                  self.assertRaisesRegex(ValueError, 'bad rate')):
                self.tool.switch(config, 'vga90', self.modes, True)
            self.assertEqual(config.read_text(), old)
            self.assertEqual(next(Path(tmp).glob('*.backup-*')).read_text(), old)
            self.assertEqual(run.call_count, 4)
            self.assertEqual(run.call_args.args[0], ['systemctl', 'start', 'attendance-camera-tunnel.service'])


if __name__ == '__main__':
    unittest.main()

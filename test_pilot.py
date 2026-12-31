import unittest
from unittest.mock import patch
import pilot

class Tests(unittest.TestCase):
    @patch('pilot.api')
    def test_visibility(self, api):
        def response(path):
            if '?' in path:
                return [dict(commit=dict(committer=dict(date='2026-01-01')),sha='abc')]
            return dict(visibility='public' if path.endswith('sabili') else 'private',
                        full_name=path[6:],archived=False)
        api.side_effect=response
        name, text=pilot.spotlight(pilot.dt.date.today())
        self.assertEqual(name,'sabili')
        self.assertIn('/commit/abc',text)

    @patch('pilot.api',return_value=dict(visibility='private'))
    def test_private(self,api):
        with self.assertRaises(RuntimeError):
            pilot.spotlight(pilot.dt.date.today())

    @patch.dict('os.environ',dict(GITHUB_REPOSITORY=pilot.HUB,GITHUB_EVENT_NAME='schedule',MODEL_TOKEN=''))
    @patch('pilot.spotlight',return_value=('projects','same'))
    @patch('pilot.Path')
    @patch('pilot.api')
    def test_repeat(self,api,path,spot):
        api.return_value=[dict(title='Project spotlight · projects'),
                          dict(title='Daily project board',state='open',body='same')]
        pilot.main()
        api.assert_called_once()

    @patch('pilot.urllib.request.urlopen')
    def test_model_request(self, send):
        send.return_value.__enter__.return_value.read.return_value = b'{"choices":[]}'
        self.assertEqual(pilot.model_request({'model':'example'},'dummy'),{'choices':[]})
        request = send.call_args.args[0]
        self.assertEqual(request.host, 'models.github.ai')
        self.assertEqual(request.get_header('Authorization'), 'Bearer dummy')
        self.assertEqual(request.get_method(), 'POST')

    @patch.dict('os.environ', dict(MODEL_TOKEN='dummy', GH_AGENT_TOKEN='dummy'))
    @patch('pilot.api')
    @patch('pilot.model_request', side_effect=RuntimeError('invalid JSON'))
    @patch('builtins.print')
    def test_model_unavailable(self, log, model, api):
        pilot.propose('projects', pilot.dt.date.today())
        api.assert_not_called()
        self.assertIn('::warning::AI draft skipped', log.call_args.args[0])

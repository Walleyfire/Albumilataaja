import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
import requests
import app


def release(tag='v99.0.0'):
    return {'tag_name':tag,'assets':[{'name':'Albumilataaja-Setup.exe'},{'name':'SHA256SUMS.txt'}]}


class ApplicationUpdateTests(unittest.TestCase):
    def test_application_row_shows_current_available_and_checkable_state(self):
        http=SimpleNamespace(get=Mock(return_value=SimpleNamespace(raise_for_status=lambda:None,json=lambda:release())))
        row=app.application_update_row(http=http)
        self.assertEqual(row['name'],'Albumilataaja');self.assertEqual(row['current'],app.VERSION)
        self.assertEqual(row['latest'],'99.0.0');self.assertTrue(row['can_update']);self.assertFalse(row['managed'])
        self.assertEqual(row['release']['tag_name'],'v99.0.0')
    def test_current_version_and_failed_or_incomplete_checks_cannot_be_selected(self):
        for data in (release('v'+app.VERSION),release('v0.0.1'),dict(release(),assets=[]),dict(release(),draft=True)):
            http=SimpleNamespace(get=Mock(return_value=SimpleNamespace(raise_for_status=lambda:None,json=lambda:data)))
            self.assertFalse(app.application_update_row(http=http)['can_update'])
        http=SimpleNamespace(get=Mock(side_effect=requests.Timeout('offline')))
        row=app.application_update_row(http=http);self.assertFalse(row['can_update']);self.assertTrue(row['error'])
    def target(self):
        return SimpleNamespace(busy=False,cancel=threading.Event(),emit=Mock(),run_job=lambda fn:fn(),install_application_update=Mock())
    def dialog(self,selected):
        return SimpleNamespace(selected=lambda:selected,rows=[dict(row) for row in selected],check=SimpleNamespace(configure=Mock()),install=SimpleNamespace(configure=Mock()))
    def test_combined_update_installs_tools_before_app_and_never_passes_app_to_tool_installer(self):
        target=self.target();order=[]
        application={'key':'albumilataaja','release':release(),'current':app.VERSION,'latest':'99.0.0','available':True,'can_update':True,'managed':False,'error':''}
        tool={'key':'yt-dlp','current':'2026.11.23','latest':'2026.12.01','available':True,'can_update':True,'managed':False,'error':''}
        dialog=self.dialog([application,tool])
        def install(rows,*args):
            self.assertEqual([row['key'] for row in rows],['yt-dlp']);order.append('tools');return {'yt-dlp':'2026.12.01'}
        target.install_application_update.side_effect=lambda data:order.append('app')
        with patch.object(app,'install_tool_releases',side_effect=install):app.App.install_tools(target,dialog)
        self.assertEqual(order,['tools','app'])
        target.install_application_update.assert_called_once_with(application['release'])
    def test_application_only_does_not_run_tool_installer_and_tool_failure_does_not_start_app_installer(self):
        application={'key':'albumilataaja','release':release()}
        target=self.target()
        with patch.object(app,'install_tool_releases') as tools:app.App.install_tools(target,self.dialog([application]))
        tools.assert_not_called();target.install_application_update.assert_called_once()
        target=self.target()
        with patch.object(app,'install_tool_releases',side_effect=RuntimeError('tool failed')):
            with self.assertRaises(RuntimeError):app.App.install_tools(target,self.dialog([application,{'key':'yt-dlp'}]))
        target.install_application_update.assert_not_called()


if __name__=='__main__':unittest.main()

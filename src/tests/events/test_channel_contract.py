"""Public channel names used by publishers and subscribers."""
import unittest
from unittest.mock import Mock
from uuid import UUID

from events import channels
from projects.projects.models import Project
from users.models import User
from workspaces.workspaces.models import Workspace


class ChannelContract(unittest.TestCase):
    def test_system(self):
        self.assertEqual(channels.system_channel(), "system")

    def test_scoped_channels(self):
        uid = UUID("ffffffff-ffff-ffff-ffff-ffffffffffff")
        for build, model, keyword, prefix in (
            (channels.user_channel, User, "user", "users."),
            (channels.project_channel, Project, "project", "projects."),
            (channels.workspace_channel, Workspace, "workspace", "workspaces."),
        ):
            obj = Mock(spec=model)
            obj.b64id = "cached-id"
            for label, value, suffix in (
                ("plain", "AbC", "AbC"),
                ("empty", "", ""),
                ("opaque", " X.y ", " X.y "),
                ("uuid", uid, "_____________________w"),
                ("model", obj, "cached-id"),
            ):
                with self.subTest(channel=keyword, case=label):
                    self.assertEqual(build(**{keyword: value}), prefix + suffix)

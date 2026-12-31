# -*- coding: utf-8 -*-
# Copyright (C) 2024-2026 BIRU
#
# This file is part of Tenzu.
#
# Tenzu is free software: you can redistribute it and/or modify it
# under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#
# You can contact BIRU at ask@biru.sh
from uuid import UUID

from commons.utils.uuid import encode_uuid_to_b64str
from projects.projects.models import Project
from users.models import User
from workspaces.workspaces.models import Workspace

_SYSTEM_CHANNEL_PATTERN = "system"
_USER_CHANNEL_PATTERN = "users.{id}"
_PROJECT_CHANNEL_PATTERN = "projects.{id}"
_WORKSPACE_CHANNEL_PATTERN = "workspaces.{id}"


def system_channel() -> str:
    return _SYSTEM_CHANNEL_PATTERN


def _channel_key(resource: User | Project | Workspace | str | UUID, model_type: type) -> str:
    if isinstance(resource, model_type):
        return resource.b64id
    if isinstance(resource, UUID):
        return encode_uuid_to_b64str(resource)
    return resource


def user_channel(user: User | str | UUID) -> str:
    return _USER_CHANNEL_PATTERN.format(id=_channel_key(user, User))


def project_channel(project: Project | str | UUID) -> str:
    """
    prefer passing Project or str to make use of cached b64id,
    use UUID if you are dealing with non prefetched related objects
    """
    return _PROJECT_CHANNEL_PATTERN.format(id=_channel_key(project, Project))


def workspace_channel(workspace: Workspace | str | UUID) -> str:
    """
    prefer passing Workspace or str to make use of cached b64id,
    use UUID if you are dealing with non prefetched related objects
    """
    return _WORKSPACE_CHANNEL_PATTERN.format(id=_channel_key(workspace, Workspace))

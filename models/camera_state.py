from dataclasses import dataclass

from models.camera_pose import CameraPose

from navigation.navigation_mode import NavigationMode


@dataclass(frozen=True)
class CameraState:

    pose: CameraPose

    reset_pose: CameraPose

    navigation_mode: NavigationMode
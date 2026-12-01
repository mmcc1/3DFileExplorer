#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

import logging

import ntpath

from models.gateway_type import GatewayType

from models.gateway_crossing_event import GatewayCrossingEvent

from models.directory_transition_result import (
    DirectoryTransitionResult
)

from navigation.gateway_arrival_resolver import (
    GatewayArrivalResolver
)

from navigation.environment_overview_resolver import (
    EnvironmentOverviewResolver
)


class DirectoryTransitionController:

    def __init__(
        self,
        environment_manager,
        camera_controller,
        crossing_monitor,
        arrival_resolver=None,
        overview_resolver=None
    ):

        self.environment_manager = (
            environment_manager
        )

        self.camera_controller = (
            camera_controller
        )

        self.crossing_monitor = (
            crossing_monitor
        )

        if arrival_resolver is None:

            arrival_resolver = GatewayArrivalResolver(
                arrival_height=camera_controller.eye_height
            )

        if overview_resolver is None:

            overview_resolver = (
                EnvironmentOverviewResolver()
            )

        self.arrival_resolver = arrival_resolver

        self.overview_resolver = overview_resolver

        self.transition_in_progress = False

        self.recovery_required = False

        self.logger = logging.getLogger(
            __name__
        )


    @staticmethod
    def normalise_path(
        path
    ):

        return ntpath.normcase(
            ntpath.normpath(path)
        )


    def reject_transition(
        self,
        message,
        destination_path=None
    ):

        active_path = (
            self.environment_manager.active_directory_path
        )

        result = DirectoryTransitionResult(
            successful=False,
            previous_directory_path=active_path,
            destination_directory_path=destination_path,
            active_directory_path=active_path,
            rejected=True,
            error_message=message
        )

        return result


    def transition(
        self,
        event
    ):

        if not isinstance(
            event,
            GatewayCrossingEvent
        ):

            raise TypeError(
                "Expected a gateway crossing event."
            )

        metadata = event.metadata

        destination_path = (
            metadata.destination_path
        )

        if self.transition_in_progress:

            return self.reject_transition(
                message="A directory transition is already in progress.",
                destination_path=destination_path
            )

        if self.recovery_required:

            return self.reject_transition(
                message="Directory navigation requires recovery.",
                destination_path=destination_path
            )

        manager = self.environment_manager

        if manager.replacement_in_progress:

            return self.reject_transition(
                message="An environment replacement is already in progress.",
                destination_path=destination_path
            )

        previous_path = (
            manager.active_directory_path
        )

        if previous_path is None:

            return self.reject_transition(
                message="There is no active directory.",
                destination_path=destination_path
            )

        if metadata.gateway_type not in (
            GatewayType.CHILD_DIRECTORY,
            GatewayType.PARENT_DIRECTORY
        ):

            return self.reject_transition(
                message="Unsupported gateway type.",
                destination_path=destination_path
            )

        if self.normalise_path(
            previous_path
        ) == self.normalise_path(
            destination_path
        ):

            return self.reject_transition(
                message="The destination directory is already active.",
                destination_path=destination_path
            )

        self.transition_in_progress = True

        try:

            result = self.execute_transition(
                previous_path=previous_path,
                destination_path=destination_path,
                gateway_type=metadata.gateway_type
            )

            return result

        finally:

            self.transition_in_progress = False


    def execute_transition(
        self,
        previous_path,
        destination_path,
        gateway_type
    ):

        manager = self.environment_manager

        camera = self.camera_controller

        monitor = self.crossing_monitor

        previous_environment = (
            manager.active_environment
        )

        monitoring_was_enabled = (
            monitor.enabled
        )

        camera_state = None

        replacement = None

        arrival = None

        camera_modified = False

        destination_committed = False

        try:

            monitor.disable()

            camera_state = camera.capture_state()

            replacement = manager.prepare_directory(
                destination_path
            )

            arrival = self.arrival_resolver.resolve(
                previous_directory_path=previous_path,
                destination_layout=replacement.layout,
                departure_gateway_type=gateway_type
            )

            overview = self.overview_resolver.resolve(
                replacement.layout
            )

            manager.commit_replacement()

            # Mark the camera as modified before invoking
            # operations that may fail after partial changes.

            camera_modified = True

            camera.reposition(
                position=arrival.position,
                orientation=arrival.orientation,
                navigation_mode=camera_state.navigation_mode
            )

            camera.set_reset_position(
                position=overview.position,
                orientation=overview.orientation
            )

            # Synchronise monitoring while rollback is
            # still possible.

            if monitoring_was_enabled:

                monitor.enable()

            else:

                monitor.disable()

            manager.finalise_replacement()

            destination_committed = True

        except Exception as exception:

            self.logger.exception(
                "Directory transition to '%s' failed.",
                destination_path
            )

            # Finalisation may have cleared the replacement
            # state before an exception was raised.

            if replacement is not None:

                if (
                    manager.active_environment is replacement
                    and not manager.has_pending_replacement
                ):

                    destination_committed = True

            result = self.handle_transition_failure(
                exception=exception,
                previous_environment=previous_environment,
                previous_path=previous_path,
                destination_path=destination_path,
                camera_state=camera_state,
                camera_modified=camera_modified,
                monitoring_was_enabled=monitoring_was_enabled,
                destination_committed=destination_committed,
                arrival=arrival
            )

            return result

        result = DirectoryTransitionResult(
            successful=True,
            previous_directory_path=previous_path,
            destination_directory_path=destination_path,
            active_directory_path=manager.active_directory_path,
            arrival=arrival,
            destination_committed=True
        )

        return result


    def handle_transition_failure(
        self,
        exception,
        previous_environment,
        previous_path,
        destination_path,
        camera_state,
        camera_modified,
        monitoring_was_enabled,
        destination_committed,
        arrival
    ):

        manager = self.environment_manager

        recovery_errors = []

        self.suspend_monitoring(
            recovery_errors
        )

        if not destination_committed:

            self.restore_environment(
                previous_environment=previous_environment,
                recovery_errors=recovery_errors
            )

            if camera_modified:

                self.restore_camera(
                    camera_state=camera_state,
                    recovery_errors=recovery_errors
                )

        else:

            recovery_errors.append(
                "The destination environment has already "
                "been finalised."
            )

        if not recovery_errors:

            self.restore_monitoring(
                monitoring_was_enabled=monitoring_was_enabled,
                recovery_errors=recovery_errors
            )

        if recovery_errors:

            self.recovery_required = True

            self.suspend_monitoring(
                recovery_errors
            )

        result = DirectoryTransitionResult(
            successful=False,
            previous_directory_path=previous_path,
            destination_directory_path=destination_path,
            active_directory_path=manager.active_directory_path,
            arrival=arrival if destination_committed else None,
            destination_committed=destination_committed,
            recovery_failed=bool(recovery_errors),
            error_message=str(exception),
            recovery_errors=tuple(recovery_errors)
        )

        return result


    def suspend_monitoring(
        self,
        recovery_errors
    ):

        try:

            self.crossing_monitor.disable()

        except Exception as exception:

            self.record_recovery_error(
                recovery_errors=recovery_errors,
                operation="Suspend gateway monitoring",
                exception=exception
            )


    def restore_environment(
        self,
        previous_environment,
        recovery_errors
    ):

        manager = self.environment_manager

        try:

            if manager.has_pending_replacement:

                manager.rollback_replacement()

            if manager.replacement_in_progress:

                raise RuntimeError(
                    "Environment replacement remains in progress."
                )

            if manager.active_environment is not previous_environment:

                raise RuntimeError(
                    "The previous environment is not active."
                )

            if previous_environment is not None:

                if not previous_environment.is_materialised:

                    raise RuntimeError(
                        "The previous environment is not materialised."
                    )

                if not previous_environment.is_visible:

                    raise RuntimeError(
                        "The previous environment is not visible."
                    )

        except Exception as exception:

            self.record_recovery_error(
                recovery_errors=recovery_errors,
                operation="Restore previous environment",
                exception=exception
            )


    def restore_camera(
        self,
        camera_state,
        recovery_errors
    ):

        try:

            self.camera_controller.restore_state(
                camera_state
            )

        except Exception as exception:

            self.record_recovery_error(
                recovery_errors=recovery_errors,
                operation="Restore camera state",
                exception=exception
            )


    def restore_monitoring(
        self,
        monitoring_was_enabled,
        recovery_errors
    ):

        try:

            if monitoring_was_enabled:

                self.crossing_monitor.enable()

            else:

                self.crossing_monitor.disable()

        except Exception as exception:

            self.record_recovery_error(
                recovery_errors=recovery_errors,
                operation="Restore gateway monitoring",
                exception=exception
            )


    def record_recovery_error(
        self,
        recovery_errors,
        operation,
        exception
    ):

        message = (
            f"{operation}: {exception}"
        )

        recovery_errors.append(
            message
        )

        self.logger.exception(
            message
        )
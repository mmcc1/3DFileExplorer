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

from environment.environment import Environment

from models.environment_type import EnvironmentType

from models.environment_location import EnvironmentLocation


class EnvironmentManager:

    def __init__(
        self,
        parent,
        factories
    ):

        self.parent = parent

        self.factories = self.validate_factories(
            factories
        )

        self.logger = logging.getLogger(
            __name__
        )

        self.active_environment = None

        self.pending_environment = None

        self.previous_environment = None

        self.replacement_committed = False

        self.preparation_in_progress = False

        self.destroyed = False

        self._destruction_started = False

        self._retired_environments = []

        self.node = self.parent.attachNewNode(
            "environments"
        )


    @staticmethod
    def validate_factories(
        factories
    ):

        if not isinstance(
            factories,
            dict
        ):

            raise TypeError(
                "Expected an environment factory dictionary."
            )

        if not factories:

            raise ValueError(
                "At least one environment factory is required."
            )

        for environment_type, factory in factories.items():

            if not isinstance(
                environment_type,
                EnvironmentType
            ):

                raise TypeError(
                    "Invalid environment factory type."
                )

            create = getattr(
                factory,
                "create",
                None
            )

            if not callable(create):

                raise TypeError(
                    "Environment factory must provide a create method."
                )

        return dict(
            factories
        )


    @property
    def destruction_started(self):

        return self._destruction_started


    @property
    def retired_environment_count(self):

        return len(
            self._retired_environments
        )


    def get_retired_environments(self):

        return tuple(
            self._retired_environments
        )


    @property
    def has_active_environment(self):

        if self.destruction_started:

            return False

        environment = self.active_environment

        if environment is None:

            return False

        return environment.is_materialised


    @property
    def active_location(self):

        if not self.has_active_environment:

            return None

        return (
            self.active_environment.location
        )


    @property
    def has_pending_replacement(self):

        return (
            self.pending_environment is not None
        )


    @property
    def has_committed_replacement(self):

        return (

            self.has_pending_replacement

            and self.replacement_committed
        )


    @property
    def replacement_in_progress(self):

        return (

            self.preparation_in_progress

            or self.has_pending_replacement
        )


    def ensure_available(self):

        if self.destroyed:

            raise RuntimeError(
                "The environment manager has been destroyed."
            )

        if self.destruction_started:

            raise RuntimeError(
                "Environment manager destruction has started."
            )


    def ensure_no_pending_replacement(self):

        if self.replacement_in_progress:

            raise RuntimeError(
                "An environment replacement is already in progress."
            )


    def ensure_pending_replacement(self):

        if not self.has_pending_replacement:

            raise RuntimeError(
                "There is no pending environment replacement."
            )


    def clear_replacement_state(self):

        self.pending_environment = None

        self.previous_environment = None

        self.replacement_committed = False


    def get_factory(
        self,
        location
    ):

        if not isinstance(
            location,
            EnvironmentLocation
        ):

            raise TypeError(
                "Expected an environment location."
            )

        factory = self.factories.get(
            location.environment_type
        )

        if factory is None:

            raise ValueError(
                "No factory is registered for environment type "
                f"'{location.environment_type.value}'."
            )

        return factory


    def load_environment(
        self,
        location
    ):

        replacement = self.prepare_environment(
            location
        )

        try:

            self.commit_replacement()

            self.finalise_replacement()

        except Exception:

            if self.has_pending_replacement:

                self.rollback_replacement()

            raise

        return replacement


    def reload_environment(self):

        self.ensure_available()

        location = self.active_location

        if location is None:

            raise RuntimeError(
                "There is no active environment to reload."
            )

        environment = self.load_environment(
            location
        )

        return environment


    def prepare_environment(
        self,
        location
    ):

        self.ensure_available()

        self.ensure_no_pending_replacement()

        self.preparation_in_progress = True

        try:

            self.retry_retired_environments()

            replacement = self.create_environment(
                location
            )

            self.previous_environment = (
                self.active_environment
            )

            self.pending_environment = replacement

            self.replacement_committed = False

            return replacement

        finally:

            self.preparation_in_progress = False


    def create_environment(
        self,
        location
    ):

        self.ensure_available()

        factory = self.get_factory(
            location
        )

        environment = factory.create(

            parent=self.node,

            location=location
        )

        # Never release the active environment if a
        # defective factory returns an existing instance.

        if any(

            environment is existing

            for existing in (

                self.active_environment,

                self.pending_environment,

                self.previous_environment
            )

            if existing is not None
        ):

            raise RuntimeError(
                "Environment factory returned an existing environment."
            )

        if any(

            environment is retired

            for retired in self._retired_environments
        ):

            raise RuntimeError(
                "Environment factory returned a retired environment."
            )

        if not isinstance(
            environment,
            Environment
        ):

            raise TypeError(
                "Environment factory returned an invalid environment."
            )

        try:

            self.validate_created_environment(

                environment=environment,

                location=location
            )

        except Exception:

            self.release_environment(
                environment
            )

            raise

        return environment


    @staticmethod
    def validate_created_environment(
        environment,
        location
    ):

        if environment.location != location:

            raise ValueError(
                "Environment factory returned an incorrect location."
            )

        if not environment.is_materialised:

            raise RuntimeError(
                "Environment materialisation did not complete."
            )

        if environment.is_visible:

            raise RuntimeError(
                "Environment factory returned a visible environment."
            )


    def commit_replacement(self):

        self.ensure_available()

        self.ensure_pending_replacement()

        if self.replacement_committed:

            raise RuntimeError(
                "The environment replacement has already been committed."
            )

        previous = self.previous_environment

        replacement = self.pending_environment

        try:

            if previous is not None:

                previous.hide()

            replacement.show()

        except Exception:

            self.rollback_replacement()

            raise

        self.active_environment = replacement

        self.replacement_committed = True

        return replacement


    def finalise_replacement(self):

        self.ensure_available()

        self.ensure_pending_replacement()

        if not self.replacement_committed:

            raise RuntimeError(
                "Cannot finalise an uncommitted environment replacement."
            )

        previous = self.previous_environment

        replacement = self.pending_environment

        # Clear rollback state before releasing the
        # previous environment. The replacement is permanent.

        self.clear_replacement_state()

        if previous is not None:

            self.release_environment(
                previous
            )

        return replacement


    def rollback_replacement(self):

        self.ensure_available()

        self.ensure_pending_replacement()

        previous = self.previous_environment

        replacement = self.pending_environment

        committed = self.replacement_committed

        self.active_environment = previous

        try:

            self.release_environment(
                replacement
            )

            if previous is not None:

                if committed or not previous.is_visible:

                    previous.show()

        finally:

            self.clear_replacement_state()

        return previous


    def activate_environment(
        self,
        replacement
    ):

        self.ensure_available()

        self.ensure_no_pending_replacement()

        if not isinstance(
            replacement,
            Environment
        ):

            raise TypeError(
                "Expected an environment."
            )

        if replacement.destruction_started:

            raise RuntimeError(
                "Cannot activate an environment "
                "whose destruction has started."
            )

        if any(

            replacement is retired

            for retired in self._retired_environments
        ):

            raise RuntimeError(
                "Cannot activate a retired environment."
            )

        previous = self.active_environment

        if replacement is previous:

            return

        try:

            if previous is not None:

                previous.hide()

            replacement.show()

        except Exception:

            self.restore_previous_environment(

                previous=previous,

                replacement=replacement
            )

            raise

        self.active_environment = replacement

        if previous is not None:

            self.release_environment(
                previous
            )


    def restore_previous_environment(
        self,
        previous,
        replacement
    ):

        self.release_environment(
            replacement
        )

        if previous is not None:

            try:

                previous.show()

            except Exception:

                self.logger.exception(
                    "Failed to restore the previous environment visibility."
                )

    
    def retire_environment(
        self,
        environment
    ):

        if any(

            environment is retired

            for retired in self._retired_environments
        ):

            return

        self._retired_environments.append(
            environment
        )


    def release_environment(
        self,
        environment
    ):

        # Establish retained ownership before attempting
        # destruction.

        self.retire_environment(
            environment
        )

        try:

            environment.destroy()

            if not environment.destroyed:

                raise RuntimeError(
                    "Environment destruction did not complete."
                )

        except Exception:

            self.logger.exception(

                "Failed to completely release environment '%s'.",

                environment.location.display_name
            )

            return False

        self._retired_environments = [

            retired

            for retired in self._retired_environments

            if retired is not environment
        ]

        return True


    def retry_retired_environments(self):

        environments = (
            self.get_retired_environments()
        )

        released_count = 0

        for environment in environments:

            released = self.release_environment(
                environment
            )

            if released:

                released_count += 1

        return released_count


    def get_directory_gateways(self):

        if not self.has_active_environment:

            return ()

        gateways = (
            self.active_environment.get_directory_gateways()
        )

        return gateways


    def destroy(self):

        if self.destroyed:

            return

        if self.preparation_in_progress:

            raise RuntimeError(
                "Cannot destroy the manager during environment preparation."
            )

        self._destruction_started = True

        # Transfer all remaining environment ownership
        # into the retirement collection before clearing
        # the active and replacement references.

        for environment in (

            self.active_environment,

            self.pending_environment,

            self.previous_environment
        ):

            if environment is None:

                continue

            self.retire_environment(
                environment
            )

        self.active_environment = None

        self.clear_replacement_state()

        self.retry_retired_environments()

        if self.retired_environment_count > 0:

            raise RuntimeError(

                "Failed to destroy "

                f"{self.retired_environment_count} "

                "environment(s)."
            )

        if not self.node.isEmpty():

            self.node.removeNode()

        self.destroyed = True
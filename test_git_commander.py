#!/usr/bin/env python3
"""
Tests for Git Commander game.
Focuses on regression tests for reported bugs.
"""

import os
import sys
import tempfile
import shutil
import subprocess
import unittest
from unittest.mock import patch, MagicMock
from io import StringIO

# Import the game module
import git_commander
from git_commander import GitCommander, Colors


class TestShipStatus(unittest.TestCase):
    """Regression tests for ship status bug - hull should start below 100%."""

    def test_initial_ship_status_below_max(self):
        """Ship should start with damaged status, not at 100%."""
        game = GitCommander()

        # All values should be below 100 to allow for repair progression
        self.assertLess(game.hull, 100, "Hull should start below 100%")
        self.assertLess(game.power, 100, "Power should start below 100%")
        self.assertLess(game.crew, 100, "Crew should start below 100%")

    def test_initial_values_are_reasonable(self):
        """Ship should start damaged but not critically."""
        game = GitCommander()

        # Should be damaged but survivable
        self.assertGreater(game.hull, 0, "Hull should be above 0%")
        self.assertGreater(game.power, 0, "Power should be above 0%")
        self.assertGreater(game.crew, 0, "Crew should be above 0%")

    def test_repair_increases_status(self):
        """repair_ship should increase values."""
        game = GitCommander()
        initial_hull = game.hull
        initial_power = game.power
        initial_crew = game.crew

        game.repair_ship(hull_rep=10, power_rep=10, crew_rep=10)

        self.assertEqual(game.hull, initial_hull + 10)
        self.assertEqual(game.power, initial_power + 10)
        self.assertEqual(game.crew, initial_crew + 10)

    def test_repair_caps_at_100(self):
        """repair_ship should not exceed 100%."""
        game = GitCommander()
        game.hull = 95
        game.power = 95
        game.crew = 95

        game.repair_ship(hull_rep=20, power_rep=20, crew_rep=20)

        self.assertEqual(game.hull, 100)
        self.assertEqual(game.power, 100)
        self.assertEqual(game.crew, 100)

    def test_damage_decreases_status(self):
        """damage_ship should decrease values."""
        game = GitCommander()
        initial_hull = game.hull

        game.damage_ship(hull_dmg=10)

        self.assertEqual(game.hull, initial_hull - 10)

    def test_damage_floors_at_zero(self):
        """damage_ship should not go below 0%."""
        game = GitCommander()
        game.hull = 5

        game.damage_ship(hull_dmg=20)

        self.assertEqual(game.hull, 0)


class TestMainBranchDetection(unittest.TestCase):
    """Regression tests for main branch bug - should use 'main' not 'master'."""

    def test_default_branch_is_main(self):
        """Default branch should be 'main'."""
        game = GitCommander()
        self.assertEqual(game.main_branch, "main")

    def test_git_init_creates_main_branch(self):
        """git init should create a 'main' branch, not 'master'."""
        game = GitCommander()
        game.setup_temp_repo()

        try:
            # Run git init and set branch to main (compatible with older git)
            success, output = game.run_git("git init")
            self.assertTrue(success, f"git init failed: {output}")

            # Set the branch to main using symbolic-ref
            success, _ = game.run_git("git symbolic-ref HEAD refs/heads/main")
            self.assertTrue(success, "Failed to set HEAD to main")

            # Check the branch name via symbolic-ref
            success, branch = game.run_git("git symbolic-ref --short HEAD")
            self.assertTrue(success)
            self.assertEqual(branch.strip(), "main", f"Branch should be 'main', got '{branch.strip()}'")
        finally:
            game.cleanup()

    def test_level5_uses_stored_main_branch(self):
        """Level 5 should use self.main_branch, not hardcoded value."""
        game = GitCommander()
        game.main_branch = "main"

        # Check that intro_level_5 references self.main_branch
        # We can verify by checking the method uses the attribute
        import inspect
        source = inspect.getsource(game.intro_level_5)
        self.assertIn("self.main_branch", source,
                      "intro_level_5 should use self.main_branch")

        source = inspect.getsource(game.mission_level_5)
        self.assertIn("self.main_branch", source,
                      "mission_level_5 should use self.main_branch")


class TestGitOperations(unittest.TestCase):
    """Tests for git operations in the game."""

    def setUp(self):
        """Set up a game instance with temp repo."""
        self.game = GitCommander()
        self.game.setup_temp_repo()

    def tearDown(self):
        """Clean up temp repo."""
        self.game.cleanup()

    def test_run_git_success(self):
        """run_git should return success for valid commands."""
        # First init the repo
        success, _ = self.game.run_git("git init")
        self.assertTrue(success)

        # git status should work
        success, output = self.game.run_git("git status")
        self.assertTrue(success)

    def test_run_git_failure(self):
        """run_git should return failure for invalid commands."""
        success, output = self.game.run_git("git invalid-command-xyz")
        self.assertFalse(success)

    def test_temp_repo_is_isolated(self):
        """Temp repo should be in a temporary directory."""
        self.assertIn("git_commander_", self.game.repo_path)
        self.assertTrue(os.path.isdir(self.game.repo_path))

    def test_cleanup_removes_temp_repo(self):
        """cleanup should remove the temp directory."""
        repo_path = self.game.repo_path
        self.assertTrue(os.path.exists(repo_path))

        self.game.cleanup()

        self.assertFalse(os.path.exists(repo_path))


class TestMissionLevel1(unittest.TestCase):
    """Tests for mission level 1 (git init)."""

    def setUp(self):
        """Set up a game instance with temp repo."""
        self.game = GitCommander()
        self.game.setup_temp_repo()

    def tearDown(self):
        """Clean up temp repo."""
        self.game.cleanup()

    @patch.object(GitCommander, 'get_command')
    def test_git_init_succeeds(self, mock_get_command):
        """Typing 'git init' should complete the mission."""
        mock_get_command.return_value = "git init"

        result = self.game.mission_level_1()

        self.assertTrue(result)
        self.assertEqual(self.game.main_branch, "main")

    @patch.object(GitCommander, 'get_command')
    def test_wrong_command_damages_ship(self, mock_get_command):
        """Wrong commands should damage the ship."""
        # Return wrong command then quit
        mock_get_command.side_effect = ["wrong command", "quit"]
        initial_hull = self.game.hull

        self.game.mission_level_1()

        self.assertLess(self.game.hull, initial_hull)

    @patch.object(GitCommander, 'get_command')
    def test_help_does_not_damage_ship(self, mock_get_command):
        """Typing 'help' should not damage the ship."""
        mock_get_command.side_effect = ["help", "git init"]
        initial_hull = self.game.hull

        self.game.mission_level_1()

        # Hull should only have been repaired, not damaged
        self.assertGreaterEqual(self.game.hull, initial_hull)

    @patch.object(GitCommander, 'get_command')
    def test_status_does_not_damage_ship(self, mock_get_command):
        """Typing 'status' should not damage the ship."""
        mock_get_command.side_effect = ["status", "git init"]
        initial_hull = self.game.hull

        self.game.mission_level_1()

        self.assertGreaterEqual(self.game.hull, initial_hull)

    @patch.object(GitCommander, 'get_command')
    def test_quit_exits_mission(self, mock_get_command):
        """Typing 'quit' should exit the mission."""
        mock_get_command.return_value = "quit"

        result = self.game.mission_level_1()

        self.assertFalse(result)


class TestMissionLevel5(unittest.TestCase):
    """Tests for mission level 5 (merge)."""

    def setUp(self):
        """Set up a game with completed prior levels."""
        self.game = GitCommander()
        self.game.setup_temp_repo()

        # Set up repo state as it would be after levels 1-4
        self.game.run_git("git init")
        self.game.run_git("git symbolic-ref HEAD refs/heads/main")
        self.game.main_branch = "main"

        # Create initial commit
        with open(os.path.join(self.game.repo_path, "ship_log.txt"), "w") as f:
            f.write("Initial log\n")
        self.game.run_git("git add ship_log.txt")
        self.game.run_git("git config user.email 'test@test.com'")
        self.game.run_git("git config user.name 'Test'")
        self.game.run_git("git commit -m 'Initial commit'")

        # Create and switch to experimental branch
        self.game.run_git("git checkout -b experimental-repairs")

        # Make a commit on experimental branch
        with open(os.path.join(self.game.repo_path, "repairs.txt"), "w") as f:
            f.write("Repairs done\n")
        self.game.run_git("git add repairs.txt")
        self.game.run_git("git commit -m 'Repairs'")

    def tearDown(self):
        """Clean up temp repo."""
        self.game.cleanup()

    @patch.object(GitCommander, 'get_command')
    def test_checkout_main_works(self, mock_get_command):
        """'git checkout main' should work when main branch exists."""
        mock_get_command.side_effect = ["git checkout main", "git merge experimental-repairs"]

        result = self.game.mission_level_5()

        self.assertTrue(result, "Mission 5 should succeed with correct commands")

    @patch.object(GitCommander, 'get_command')
    def test_merge_requires_checkout_first(self, mock_get_command):
        """Merge should require checking out main first."""
        # Try to merge without checkout, then do it correctly
        mock_get_command.side_effect = [
            "git merge experimental-repairs",  # Should fail/warn
            "git checkout main",
            "git merge experimental-repairs"
        ]

        result = self.game.mission_level_5()

        self.assertTrue(result)


class TestMissionLevel7(unittest.TestCase):
    """Tests for mission level 7 (stash) - regression test for stash bug."""

    def setUp(self):
        """Set up a game with completed prior levels."""
        self.game = GitCommander()
        self.game.setup_temp_repo()

        # Set up repo state as it would be after levels 1-6
        self.game.run_git("git init")
        self.game.run_git("git symbolic-ref HEAD refs/heads/main")
        self.game.main_branch = "main"

        # Create initial commit
        with open(os.path.join(self.game.repo_path, "ship_log.txt"), "w") as f:
            f.write("Initial log\n")
        self.game.run_git("git add ship_log.txt")
        self.game.run_git("git config user.email 'test@test.com'")
        self.game.run_git("git config user.name 'Test'")
        self.game.run_git("git commit -m 'Initial commit'")

    def tearDown(self):
        """Clean up temp repo."""
        self.game.cleanup()

    def test_stash_has_content_after_intro(self):
        """After intro_level_7, there should be stashable changes."""
        # Run the intro which sets up the scenario
        # We suppress output by capturing it
        import io
        import sys
        captured = io.StringIO()
        sys.stdout = captured

        try:
            self.game.intro_level_7()
        finally:
            sys.stdout = sys.__stdout__

        # Check that shields.txt has uncommitted changes
        success, output = self.game.run_git("git status --porcelain")
        self.assertTrue(success)
        self.assertIn("shields.txt", output, "shields.txt should have changes")
        # Could be ' M' (modified in working tree) or 'M ' (modified in index) - either is fine
        self.assertTrue("M" in output, "shields.txt should be modified (not untracked)")

    def test_stash_and_pop_works(self):
        """git stash and git stash pop should work in level 7."""
        import io
        import sys
        captured = io.StringIO()
        sys.stdout = captured

        try:
            self.game.intro_level_7()
        finally:
            sys.stdout = sys.__stdout__

        # Stash should work
        success, output = self.game.run_git("git stash")
        self.assertTrue(success, f"git stash failed: {output}")
        self.assertNotIn("No local changes", output, "There should be changes to stash")

        # Verify working directory is clean
        success, status = self.game.run_git("git status --porcelain")
        self.assertEqual(status.strip(), "", "Working directory should be clean after stash")

        # Pop should work
        success, output = self.game.run_git("git stash pop")
        self.assertTrue(success, f"git stash pop failed: {output}")

        # Verify changes are back
        success, status = self.game.run_git("git status --porcelain")
        self.assertIn("shields.txt", status, "shields.txt changes should be restored")

    @patch.object(GitCommander, 'get_command')
    def test_mission_level_7_succeeds(self, mock_get_command):
        """Mission 7 should succeed with correct stash commands."""
        import io
        import sys
        captured = io.StringIO()
        sys.stdout = captured

        try:
            self.game.intro_level_7()
            mock_get_command.side_effect = ["git stash", "git stash pop"]
            result = self.game.mission_level_7()
        finally:
            sys.stdout = sys.__stdout__

        self.assertTrue(result, "Mission 7 should succeed with git stash and git stash pop")


class TestShipDestruction(unittest.TestCase):
    """Tests for ship destruction mechanics."""

    def test_ship_destroyed_when_hull_zero(self):
        """Ship should be destroyed when hull reaches 0."""
        game = GitCommander()
        game.hull = 0

        self.assertTrue(game.is_ship_destroyed())

    def test_ship_destroyed_when_power_zero(self):
        """Ship should be destroyed when power reaches 0."""
        game = GitCommander()
        game.power = 0

        self.assertTrue(game.is_ship_destroyed())

    def test_ship_destroyed_when_crew_zero(self):
        """Ship should be destroyed when crew reaches 0."""
        game = GitCommander()
        game.crew = 0

        self.assertTrue(game.is_ship_destroyed())

    def test_ship_not_destroyed_when_healthy(self):
        """Ship should not be destroyed with positive stats."""
        game = GitCommander()

        self.assertFalse(game.is_ship_destroyed())


if __name__ == "__main__":
    # Suppress game output during tests
    unittest.main(verbosity=2)

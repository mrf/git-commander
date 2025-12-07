#!/usr/bin/env python3
"""
GIT COMMANDER: A Spaceship Adventure
=====================================
Learn Git commands by saving your starship from disaster!

You are Captain of the USS Repository, a deep space exploration vessel.
Your ship's systems run on Git-based technology, and only by mastering
Git commands can you save your crew and complete your mission.
"""

import os
import sys
import time
import random
import subprocess
import tempfile
import shutil
from typing import Optional, Callable

# ANSI Colors
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'

def clear_screen():
    os.system('clear' if os.name != 'nt' else 'cls')

def slow_print(text: str, delay: float = 0.02, end: str = '\n'):
    """Print text with a typewriter effect."""
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print(end, end='')

def print_header(text: str):
    print(f"\n{Colors.CYAN}{Colors.BOLD}{'=' * 60}")
    print(f"  {text}")
    print(f"{'=' * 60}{Colors.ENDC}\n")

def print_ship_status(hull: int, power: int, crew: int):
    """Display the ship's current status."""
    print(f"\n{Colors.BOLD}╔══════════════════════════════════════════════════════════╗")
    print(f"║  {Colors.CYAN}USS REPOSITORY - SHIP STATUS{Colors.ENDC}{Colors.BOLD}                            ║")
    print(f"╠══════════════════════════════════════════════════════════╣")

    # Hull integrity
    hull_bar = "█" * (hull // 10) + "░" * (10 - hull // 10)
    hull_color = Colors.GREEN if hull > 60 else Colors.YELLOW if hull > 30 else Colors.RED
    print(f"║  Hull Integrity: {hull_color}[{hull_bar}] {hull}%{Colors.ENDC}{Colors.BOLD}" + " " * (13 - len(str(hull))) + "║")

    # Power
    power_bar = "█" * (power // 10) + "░" * (10 - power // 10)
    power_color = Colors.GREEN if power > 60 else Colors.YELLOW if power > 30 else Colors.RED
    print(f"║  Power Systems:  {power_color}[{power_bar}] {power}%{Colors.ENDC}{Colors.BOLD}" + " " * (13 - len(str(power))) + "║")

    # Crew
    crew_bar = "█" * (crew // 10) + "░" * (10 - crew // 10)
    crew_color = Colors.GREEN if crew > 60 else Colors.YELLOW if crew > 30 else Colors.RED
    print(f"║  Crew Morale:    {crew_color}[{crew_bar}] {crew}%{Colors.ENDC}{Colors.BOLD}" + " " * (13 - len(str(crew))) + "║")

    print(f"╚══════════════════════════════════════════════════════════╝{Colors.ENDC}\n")

def print_alert(message: str, alert_type: str = "warning"):
    """Print an alert message."""
    if alert_type == "danger":
        color = Colors.RED
        symbol = "⚠ DANGER"
    elif alert_type == "success":
        color = Colors.GREEN
        symbol = "✓ SUCCESS"
    elif alert_type == "info":
        color = Colors.CYAN
        symbol = "ℹ INFO"
    else:
        color = Colors.YELLOW
        symbol = "⚡ WARNING"

    print(f"\n{color}{Colors.BOLD}[{symbol}] {message}{Colors.ENDC}")

def print_command_help(command: str, description: str, example: str):
    """Print help for a Git command."""
    print(f"\n{Colors.BLUE}╭─────────────────────────────────────────────────────────────╮")
    print(f"│ {Colors.BOLD}SHIP COMPUTER DATABASE{Colors.ENDC}{Colors.BLUE}                                      │")
    print(f"├─────────────────────────────────────────────────────────────┤")
    print(f"│ {Colors.CYAN}Command:{Colors.ENDC} {Colors.GREEN}{command}{Colors.ENDC}" + " " * (50 - len(command)) + f"{Colors.BLUE}│")
    print(f"│ {Colors.CYAN}Function:{Colors.ENDC} {description}" + " " * (49 - len(description)) + f"{Colors.BLUE}│")
    print(f"│ {Colors.CYAN}Example:{Colors.ENDC} {Colors.YELLOW}{example}{Colors.ENDC}" + " " * (50 - len(example)) + f"{Colors.BLUE}│")
    print(f"╰─────────────────────────────────────────────────────────────╯{Colors.ENDC}")


class GitCommander:
    def __init__(self):
        self.hull = 50
        self.power = 40
        self.crew = 60
        self.current_level = 0
        self.temp_dir = None
        self.repo_path = None
        self.completed_levels = []
        self.main_branch = "main"  # Will be detected after git init

        self.levels = [
            {
                "name": "AWAKENING",
                "title": "Chapter 1: The Awakening",
                "intro": self.intro_level_1,
                "mission": self.mission_level_1,
                "commands_taught": ["git init"],
            },
            {
                "name": "FIRST_LOG",
                "title": "Chapter 2: The Ship's Log",
                "intro": self.intro_level_2,
                "mission": self.mission_level_2,
                "commands_taught": ["git status", "git add", "git commit"],
            },
            {
                "name": "IDENTITY",
                "title": "Chapter 3: Identity Crisis",
                "intro": self.intro_level_3,
                "mission": self.mission_level_3,
                "commands_taught": ["git config", "git log"],
            },
            {
                "name": "BRANCHES",
                "title": "Chapter 4: Parallel Universes",
                "intro": self.intro_level_4,
                "mission": self.mission_level_4,
                "commands_taught": ["git branch", "git checkout"],
            },
            {
                "name": "MERGE",
                "title": "Chapter 5: Convergence",
                "intro": self.intro_level_5,
                "mission": self.mission_level_5,
                "commands_taught": ["git merge"],
            },
            {
                "name": "TIME_TRAVEL",
                "title": "Chapter 6: Time Paradox",
                "intro": self.intro_level_6,
                "mission": self.mission_level_6,
                "commands_taught": ["git diff", "git checkout <file>", "git reset"],
            },
            {
                "name": "STASH",
                "title": "Chapter 7: Emergency Cache",
                "intro": self.intro_level_7,
                "mission": self.mission_level_7,
                "commands_taught": ["git stash", "git stash pop"],
            },
            {
                "name": "FINALE",
                "title": "Chapter 8: The Final Commit",
                "intro": self.intro_level_8,
                "mission": self.mission_level_8,
                "commands_taught": ["All commands combined"],
            },
        ]

    def setup_temp_repo(self):
        """Create a temporary directory for Git operations."""
        if self.temp_dir:
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        self.temp_dir = tempfile.mkdtemp(prefix="git_commander_")
        self.repo_path = self.temp_dir
        os.chdir(self.repo_path)
        # Configure git to use 'main' as default branch in this repo
        os.environ['GIT_DEFAULT_BRANCH'] = 'main'

    def cleanup(self):
        """Clean up temporary files."""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)

    def run_git(self, command: str) -> tuple[bool, str]:
        """Run a git command and return success status and output."""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=self.repo_path,
                timeout=30
            )
            output = result.stdout + result.stderr
            return result.returncode == 0, output.strip()
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, str(e)

    def get_command(self, prompt: str = "captain@uss-repository:~$ ") -> str:
        """Get a command from the user."""
        try:
            return input(f"{Colors.GREEN}{prompt}{Colors.ENDC}").strip()
        except (EOFError, KeyboardInterrupt):
            return "quit"

    def damage_ship(self, hull_dmg: int = 0, power_dmg: int = 0, crew_dmg: int = 0):
        """Apply damage to the ship."""
        self.hull = max(0, self.hull - hull_dmg)
        self.power = max(0, self.power - power_dmg)
        self.crew = max(0, self.crew - crew_dmg)

        if hull_dmg > 0:
            print_alert(f"Hull integrity decreased by {hull_dmg}%!", "danger")
        if power_dmg > 0:
            print_alert(f"Power systems decreased by {power_dmg}%!", "danger")
        if crew_dmg > 0:
            print_alert(f"Crew morale decreased by {crew_dmg}%!", "danger")

    def repair_ship(self, hull_rep: int = 0, power_rep: int = 0, crew_rep: int = 0):
        """Repair the ship."""
        self.hull = min(100, self.hull + hull_rep)
        self.power = min(100, self.power + power_rep)
        self.crew = min(100, self.crew + crew_rep)

        if hull_rep > 0:
            print_alert(f"Hull integrity restored by {hull_rep}%!", "success")
        if power_rep > 0:
            print_alert(f"Power systems restored by {power_rep}%!", "success")
        if crew_rep > 0:
            print_alert(f"Crew morale boosted by {crew_rep}%!", "success")

    def is_ship_destroyed(self) -> bool:
        """Check if the ship is destroyed."""
        return self.hull <= 0 or self.power <= 0 or self.crew <= 0

    def show_intro(self):
        """Show the game introduction."""
        clear_screen()
        print(f"""{Colors.CYAN}
    ╔══════════════════════════════════════════════════════════════════════════════════════╗
    ║                                                                                      ║
    ║      ██████╗ ██╗████████╗                                                            ║
    ║     ██╔════╝ ██║╚══██╔══╝                                                            ║
    ║     ██║  ███╗██║   ██║                                                               ║
    ║     ██║   ██║██║   ██║                                                               ║
    ║     ╚██████╔╝██║   ██║                                                               ║
    ║      ╚═════╝ ╚═╝   ╚═╝                                                               ║
    ║                                                                                      ║
    ║      ██████╗ ██████╗ ███╗   ███╗███╗   ███╗ █████╗ ███╗   ██╗██████╗ ███████╗██████╗ ║
    ║     ██╔════╝██╔═══██╗████╗ ████║████╗ ████║██╔══██╗████╗  ██║██╔══██╗██╔════╝██╔══██╗║
    ║     ██║     ██║   ██║██╔████╔██║██╔████╔██║███████║██╔██╗ ██║██║  ██║█████╗  ██████╔╝║
    ║     ██║     ██║   ██║██║╚██╔╝██║██║╚██╔╝██║██╔══██║██║╚██╗██║██║  ██║██╔══╝  ██╔══██╗║
    ║     ╚██████╗╚██████╔╝██║ ╚═╝ ██║██║ ╚═╝ ██║██║  ██║██║ ╚████║██████╔╝███████╗██║  ██║║
    ║      ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ╚══════╝╚═╝  ╚═╝║
    ║                                                                                      ║
    ║                         ═══ A Spaceship Git Adventure ═══                            ║
    ║                                                                                      ║
    ╚══════════════════════════════════════════════════════════════════════════════════════╝
{Colors.ENDC}""")

        print(f"\n{Colors.YELLOW}Press ENTER to begin your journey...{Colors.ENDC}")
        input()

        clear_screen()
        print_header("PROLOGUE")

        story = """
The year is 2387. You are the newly appointed Captain of the USS Repository,
a state-of-the-art deep space exploration vessel.

Your ship runs on the revolutionary GitCore™ Engine - a quantum computer system
that manages all ship functions through version control technology.

But something has gone terribly wrong.

A cosmic storm has damaged the ship's systems. The GitCore™ has been corrupted,
and you must use your knowledge of Git commands to restore ship functions,
save your crew, and complete your mission.

The ship's AI, LINUS, will guide you through the basics. But ultimately,
the fate of the USS Repository rests in your hands.

You must learn Git to survive.
        """
        slow_print(f"{Colors.DIM}{story}{Colors.ENDC}", delay=0.01)

        print(f"\n{Colors.YELLOW}Press ENTER to continue...{Colors.ENDC}")
        input()

    # ==================== LEVEL 1: GIT INIT ====================
    def intro_level_1(self):
        clear_screen()
        print_header("Chapter 1: The Awakening")
        print_ship_status(self.hull, self.power, self.crew)

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Captain! You're awake!

The cosmic storm hit us hard. I've managed to keep basic life support online,
but the GitCore™ Engine is completely offline.

Without version control, we can't track changes to ship systems, and the
ship is falling apart. We need to reinitialize the GitCore™ immediately!

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Initialize the ship's Git repository.

The command to initialize a new Git repository is:
        """
        slow_print(story, delay=0.015)
        print_command_help("git init", "Initialize a new Git repository", "git init")

        print(f"\n{Colors.DIM}(Type 'help' for hints, 'status' to see ship status, or 'quit' to exit){Colors.ENDC}")

    def mission_level_1(self) -> bool:
        attempts = 0
        max_attempts = 5

        while attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print_command_help("git init", "Initialize a new Git repository", "git init")
                print(f"\n{Colors.DIM}Hint: Type exactly 'git init' to initialize the repository.{Colors.ENDC}")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue
            elif cmd.strip() == "git init":
                # Initialize the repository
                success, output = self.run_git("git init")
                if success:
                    # Try to set branch to 'main' (works differently on various git versions)
                    # First try symbolic-ref (works before first commit)
                    self.run_git("git symbolic-ref HEAD refs/heads/main")
                    self.main_branch = "main"

                    print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                    print_alert("GitCore™ Engine initialized! Ship systems coming online!", "success")
                    self.repair_ship(power_rep=15, hull_rep=10)
                    time.sleep(1)
                    return True
                else:
                    # git init failed, show error
                    print(f"\n{Colors.RED}[LINUS AI]: GitCore initialization failed: {output}{Colors.ENDC}")
                    attempts += 1
                    self.damage_ship(hull_dmg=5)
            else:
                attempts += 1
                self.damage_ship(hull_dmg=5)
                print(f"\n{Colors.RED}[LINUS AI]: That command didn't work, Captain!{Colors.ENDC}")
                print(f"{Colors.DIM}Attempts remaining: {max_attempts - attempts}{Colors.ENDC}")

                if self.is_ship_destroyed():
                    return False

        print_alert("Too many failed attempts! Emergency protocols activated.", "danger")
        return False

    # ==================== LEVEL 2: ADD & COMMIT ====================
    def intro_level_2(self):
        clear_screen()
        print_header("Chapter 2: The Ship's Log")
        print_ship_status(self.hull, self.power, self.crew)

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Excellent work, Captain! The GitCore™ is now online.

But we have a new problem. The ship's log files were corrupted in the storm.
We need to create a new status report and save it to the ship's permanent record.

In Git terms, we need to:
1. Check the status of our repository
2. Create a file and add it to staging
3. Commit it to our permanent history

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Create a ship status report and commit it.
        """
        slow_print(story, delay=0.015)

        print_command_help("git status", "Check repository status", "git status")
        print_command_help("git add <file>", "Stage files for commit", "git add ship_log.txt")
        print_command_help("git commit -m \"message\"", "Save changes permanently", "git commit -m \"Initial log\"")

        # Create the file for them
        with open(os.path.join(self.repo_path, "ship_log.txt"), "w") as f:
            f.write("USS Repository - Status Report\n")
            f.write("Date: Stardate 2387.142\n")
            f.write("Status: Systems recovering from cosmic storm\n")
            f.write("Captain: Newly awakened\n")

        print(f"\n{Colors.CYAN}[LINUS AI]: I've created 'ship_log.txt' for you. Now you need to:{Colors.ENDC}")
        print(f"  1. Check the status with 'git status'")
        print(f"  2. Add the file with 'git add ship_log.txt'")
        print(f"  3. Commit with 'git commit -m \"your message\"'")

    def mission_level_2(self) -> bool:
        steps = {"status": False, "add": False, "commit": False}
        attempts = 0
        max_attempts = 10

        while not all(steps.values()) and attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}Steps to complete:{Colors.ENDC}")
                print(f"  [{'✓' if steps['status'] else ' '}] git status")
                print(f"  [{'✓' if steps['add'] else ' '}] git add ship_log.txt")
                print(f"  [{'✓' if steps['commit'] else ' '}] git commit -m \"message\"")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if "git status" in cmd:
                steps["status"] = True
                print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                print_alert("Status check complete!", "info")
            elif "git add" in cmd and "ship_log.txt" in cmd:
                if success:
                    steps["add"] = True
                    print(f"\n{Colors.GREEN}File staged successfully!{Colors.ENDC}")
                    print_alert("Ship log staged for commit!", "success")
                else:
                    print(f"\n{Colors.RED}{output}{Colors.ENDC}")
            elif "git commit" in cmd and "-m" in cmd:
                if steps["add"]:
                    if success:
                        steps["commit"] = True
                        print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                        print_alert("Ship log permanently recorded!", "success")
                        self.repair_ship(hull_rep=10, crew_rep=5)
                    else:
                        print(f"\n{Colors.RED}{output}{Colors.ENDC}")
                else:
                    print(f"\n{Colors.YELLOW}[LINUS AI]: Captain, you need to stage the file with 'git add' first!{Colors.ENDC}")
            else:
                attempts += 1
                if attempts % 3 == 0:
                    self.damage_ship(power_dmg=5)
                print(f"\n{Colors.YELLOW}[LINUS AI]: Try 'help' to see what commands you need.{Colors.ENDC}")

        if all(steps.values()):
            return True
        return not self.is_ship_destroyed()

    # ==================== LEVEL 3: CONFIG & LOG ====================
    def intro_level_3(self):
        clear_screen()
        print_header("Chapter 3: Identity Crisis")
        print_ship_status(self.hull, self.power, self.crew)

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Captain, we have an unexpected problem!

The ship's identity transponder is malfunctioning. Other ships can't identify
who we are. We need to configure our Git identity so our commits are properly
attributed.

Also, reviewing the ship's log history might help us understand what happened
before the storm hit.

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Configure your identity and view the commit history.
        """
        slow_print(story, delay=0.015)

        print_command_help("git config user.name \"Name\"", "Set your username", "git config user.name \"Captain Kirk\"")
        print_command_help("git config user.email \"email\"", "Set your email", "git config user.email \"kirk@uss.fed\"")
        print_command_help("git log", "View commit history", "git log")

    def mission_level_3(self) -> bool:
        steps = {"name": False, "email": False, "log": False}
        attempts = 0
        max_attempts = 10

        while not all(steps.values()) and attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}Steps to complete:{Colors.ENDC}")
                print(f"  [{'✓' if steps['name'] else ' '}] git config user.name \"Your Name\"")
                print(f"  [{'✓' if steps['email'] else ' '}] git config user.email \"your@email.com\"")
                print(f"  [{'✓' if steps['log'] else ' '}] git log")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if "git config" in cmd and "user.name" in cmd:
                if success:
                    steps["name"] = True
                    print_alert("Captain's name registered in ship's computer!", "success")
            elif "git config" in cmd and "user.email" in cmd:
                if success:
                    steps["email"] = True
                    print_alert("Captain's comm ID registered!", "success")
            elif cmd.strip() == "git log" or cmd.startswith("git log"):
                steps["log"] = True
                print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                print_alert("Ship's history accessed!", "info")
                self.repair_ship(crew_rep=10)
            elif not success and cmd.startswith("git"):
                attempts += 1
                print(f"\n{Colors.RED}{output}{Colors.ENDC}")
            else:
                attempts += 1
                if attempts % 3 == 0:
                    self.damage_ship(power_dmg=3)

        return all(steps.values()) and not self.is_ship_destroyed()

    # ==================== LEVEL 4: BRANCHING ====================
    def intro_level_4(self):
        clear_screen()
        print_header("Chapter 4: Parallel Universes")
        print_ship_status(self.hull, self.power, self.crew)

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Captain, this is fascinating!

Our sensors are detecting parallel quantum states. In Git terms, we can
create "branches" - parallel versions of our code that can be developed
independently.

This is crucial for ship repairs! We can test dangerous modifications on a
separate branch without risking the main ship systems.

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Create a new branch for experimental repairs.
        """
        slow_print(story, delay=0.015)

        print_command_help("git branch", "List all branches", "git branch")
        print_command_help("git branch <name>", "Create a new branch", "git branch repairs")
        print_command_help("git checkout <branch>", "Switch to a branch", "git checkout repairs")
        print_command_help("git checkout -b <name>", "Create and switch", "git checkout -b repairs")

        print(f"\n{Colors.CYAN}[LINUS AI]: Create a branch called 'experimental-repairs' and switch to it!{Colors.ENDC}")

    def mission_level_4(self) -> bool:
        steps = {"branch_list": False, "create_branch": False, "switch_branch": False}
        attempts = 0
        max_attempts = 12

        while not (steps["create_branch"] and steps["switch_branch"]) and attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}You need to:{Colors.ENDC}")
                print(f"  1. Create branch 'experimental-repairs' (git branch experimental-repairs)")
                print(f"  2. Switch to it (git checkout experimental-repairs)")
                print(f"  OR use: git checkout -b experimental-repairs (does both!)")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if cmd.strip() == "git branch":
                steps["branch_list"] = True
                print(f"\n{Colors.GREEN}{output if output else '* main'}{Colors.ENDC}")
            elif "git checkout -b experimental-repairs" in cmd:
                if success:
                    steps["create_branch"] = True
                    steps["switch_branch"] = True
                    print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                    print_alert("Created and switched to experimental-repairs branch!", "success")
                    self.repair_ship(hull_rep=15, power_rep=10)
            elif "git branch experimental-repairs" in cmd:
                if success:
                    steps["create_branch"] = True
                    print_alert("Branch 'experimental-repairs' created!", "success")
                else:
                    print(f"\n{Colors.RED}{output}{Colors.ENDC}")
            elif "git checkout experimental-repairs" in cmd:
                if success:
                    steps["switch_branch"] = True
                    print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                    print_alert("Switched to experimental-repairs!", "success")
                    self.repair_ship(hull_rep=10)
                else:
                    print(f"\n{Colors.RED}{output}{Colors.ENDC}")
            else:
                attempts += 1
                if attempts % 4 == 0:
                    self.damage_ship(hull_dmg=5)

        return steps["create_branch"] and steps["switch_branch"] and not self.is_ship_destroyed()

    # ==================== LEVEL 5: MERGING ====================
    def intro_level_5(self):
        clear_screen()
        print_header("Chapter 5: Convergence")
        print_ship_status(self.hull, self.power, self.crew)

        # Make a commit on experimental branch
        with open(os.path.join(self.repo_path, "repairs.txt"), "w") as f:
            f.write("Hull patch applied to sector 7\n")
            f.write("Power conduit rerouted\n")
        self.run_git("git add repairs.txt")
        self.run_git("git commit -m 'Applied emergency repairs'")

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Captain! The experimental repairs were successful!

I've logged all the repair work in 'repairs.txt' on our experimental branch.
Now we need to merge these repairs back into the main ship systems.

This is a critical operation - we're combining parallel quantum states!

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Switch back to {self.main_branch} and merge the experimental repairs.
        """
        slow_print(story, delay=0.015)

        print_command_help(f"git checkout {self.main_branch}", f"Switch to {self.main_branch} branch", f"git checkout {self.main_branch}")
        print_command_help("git merge <branch>", "Merge branch into current", "git merge experimental-repairs")

        print(f"\n{Colors.CYAN}[LINUS AI]: First checkout {self.main_branch}, then merge experimental-repairs!{Colors.ENDC}")

    def mission_level_5(self) -> bool:
        steps = {"checkout_main": False, "merge": False}
        attempts = 0
        max_attempts = 10

        while not all(steps.values()) and attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}Steps:{Colors.ENDC}")
                print(f"  [{'✓' if steps['checkout_main'] else ' '}] git checkout {self.main_branch}")
                print(f"  [{'✓' if steps['merge'] else ' '}] git merge experimental-repairs")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if f"git checkout {self.main_branch}" in cmd:
                if success:
                    steps["checkout_main"] = True
                    print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                    print_alert(f"Switched to {self.main_branch} branch!", "success")
                else:
                    print(f"\n{Colors.RED}{output}{Colors.ENDC}")
            elif "git merge experimental-repairs" in cmd:
                if steps["checkout_main"]:
                    if success:
                        steps["merge"] = True
                        print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                        print_alert("MERGE SUCCESSFUL! Repairs integrated into main systems!", "success")
                        self.repair_ship(hull_rep=20, power_rep=15, crew_rep=10)
                    else:
                        print(f"\n{Colors.RED}{output}{Colors.ENDC}")
                else:
                    print(f"\n{Colors.YELLOW}[LINUS AI]: Switch to {self.main_branch} first before merging!{Colors.ENDC}")
            else:
                attempts += 1
                if attempts % 3 == 0:
                    self.damage_ship(power_dmg=5)

        return all(steps.values()) and not self.is_ship_destroyed()

    # ==================== LEVEL 6: DIFF AND RESET ====================
    def intro_level_6(self):
        clear_screen()
        print_header("Chapter 6: Time Paradox")
        print_ship_status(self.hull, self.power, self.crew)

        # Create a sabotaged file
        with open(os.path.join(self.repo_path, "navigation.txt"), "w") as f:
            f.write("COURSE: Alpha Centauri\n")
            f.write("SPEED: Warp 5\n")
            f.write("STATUS: Nominal\n")
        self.run_git("git add navigation.txt")
        self.run_git("git commit -m 'Set navigation course'")

        # Now sabotage it
        with open(os.path.join(self.repo_path, "navigation.txt"), "w") as f:
            f.write("COURSE: BLACK HOLE\n")
            f.write("SPEED: MAXIMUM\n")
            f.write("STATUS: COLLISION COURSE\n")

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} {Colors.RED}RED ALERT! RED ALERT!{Colors.ENDC}

Captain! Someone has sabotaged our navigation system! We're on a collision
course with a black hole!

We need to see what changed and restore the navigation to its previous state!
Git's time-travel capabilities can save us!

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Check the differences and restore the navigation file.
        """
        slow_print(story, delay=0.015)

        print_command_help("git diff", "See what changed", "git diff")
        print_command_help("git checkout -- <file>", "Discard changes to file", "git checkout -- navigation.txt")

        print(f"\n{Colors.RED}[ALARM]: COLLISION IN 60 SECONDS!{Colors.ENDC}")

    def mission_level_6(self) -> bool:
        steps = {"diff": False, "restore": False}
        attempts = 0
        max_attempts = 8

        while not steps["restore"] and attempts < max_attempts:
            remaining = max_attempts - attempts
            print(f"\n{Colors.RED}⚠ Collision in {remaining * 10} seconds...{Colors.ENDC}")

            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}Commands to try:{Colors.ENDC}")
                print(f"  git diff              - See what changed")
                print(f"  git checkout -- navigation.txt  - Restore the file")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if "git diff" in cmd:
                steps["diff"] = True
                print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                print_alert("Sabotage detected! Use 'git checkout -- navigation.txt' to restore!", "warning")
            elif "git checkout" in cmd and "navigation.txt" in cmd:
                if success:
                    steps["restore"] = True
                    print_alert("NAVIGATION RESTORED! Course corrected!", "success")
                    self.repair_ship(hull_rep=10, crew_rep=15)

                    # Verify
                    with open(os.path.join(self.repo_path, "navigation.txt"), "r") as f:
                        print(f"\n{Colors.GREEN}Current navigation:{Colors.ENDC}")
                        print(f.read())
                else:
                    print(f"\n{Colors.RED}{output}{Colors.ENDC}")
            else:
                attempts += 1
                self.damage_ship(hull_dmg=8, crew_dmg=5)

        return steps["restore"] and not self.is_ship_destroyed()

    # ==================== LEVEL 7: STASH ====================
    def intro_level_7(self):
        clear_screen()
        print_header("Chapter 7: Emergency Cache")
        print_ship_status(self.hull, self.power, self.crew)

        # First create and commit a base version of shields.txt (so it's tracked)
        with open(os.path.join(self.repo_path, "shields.txt"), "w") as f:
            f.write("SHIELD FREQUENCY: 257.4 MHz\n")
            f.write("POWER ALLOCATION: 30%\n")
            f.write("STATUS: Online\n")
        self.run_git("git add shields.txt")
        self.run_git("git commit -m 'Add shield configuration'")

        # Now create uncommitted changes (work in progress)
        with open(os.path.join(self.repo_path, "shields.txt"), "w") as f:
            f.write("SHIELD FREQUENCY: 257.4 MHz\n")
            f.write("POWER ALLOCATION: 40%\n")
            f.write("STATUS: Recalibrating...\n")

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Captain, we have a situation!

You're in the middle of recalibrating the shields, but an URGENT distress
signal just came in from a nearby ship. We need to switch to emergency
protocols immediately!

But we don't want to lose our shield work! Git has a feature called "stash"
that lets us temporarily save our work and come back to it later.

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Stash your current work, then retrieve it.
        """
        slow_print(story, delay=0.015)

        print_command_help("git stash", "Temporarily save changes", "git stash")
        print_command_help("git stash list", "See stashed changes", "git stash list")
        print_command_help("git stash pop", "Restore stashed changes", "git stash pop")

        print(f"\n{Colors.CYAN}[LINUS AI]: Stash your work, then pop it back!{Colors.ENDC}")

    def mission_level_7(self) -> bool:
        steps = {"stash": False, "pop": False}
        attempts = 0
        max_attempts = 10

        while not all(steps.values()) and attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}Steps:{Colors.ENDC}")
                print(f"  [{'✓' if steps['stash'] else ' '}] git stash")
                print(f"  [{'✓' if steps['pop'] else ' '}] git stash pop")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if cmd.strip() == "git stash":
                if success:
                    steps["stash"] = True
                    print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                    print_alert("Work stashed! Emergency protocols ready!", "success")
                    print(f"\n{Colors.CYAN}[LINUS AI]: Distress signal handled! Now restore your work with 'git stash pop'{Colors.ENDC}")
            elif "git stash list" in cmd:
                print(f"\n{Colors.GREEN}{output if output else 'No stashes'}{Colors.ENDC}")
            elif cmd.strip() == "git stash pop":
                if steps["stash"]:
                    if success:
                        steps["pop"] = True
                        print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                        print_alert("Work restored! Shield recalibration can continue!", "success")
                        self.repair_ship(power_rep=15, crew_rep=10)
                    else:
                        print(f"\n{Colors.RED}{output}{Colors.ENDC}")
                else:
                    print(f"\n{Colors.YELLOW}[LINUS AI]: Nothing stashed yet! Use 'git stash' first.{Colors.ENDC}")
            else:
                attempts += 1
                if attempts % 3 == 0:
                    self.damage_ship(crew_dmg=5)

        return all(steps.values()) and not self.is_ship_destroyed()

    # ==================== LEVEL 8: FINALE ====================
    def intro_level_8(self):
        clear_screen()
        print_header("Chapter 8: The Final Commit")
        print_ship_status(self.hull, self.power, self.crew)

        story = f"""
{Colors.CYAN}[LINUS AI]:{Colors.ENDC} Captain... we've come so far.

The ship is nearly fully operational. But for our final mission, we need to
create a complete mission report - a comprehensive log of everything we've
accomplished.

This is your final test. Use ALL the Git knowledge you've gained to:
1. Create a mission report file
2. Stage and commit it
3. View the complete log of our journey

{Colors.YELLOW}YOUR MISSION:{Colors.ENDC} Complete the final mission report.
        """
        slow_print(story, delay=0.015)

        print(f"\n{Colors.CYAN}[LINUS AI]: I'll create the mission report template for you.{Colors.ENDC}")

        with open(os.path.join(self.repo_path, "mission_report.txt"), "w") as f:
            f.write("═══════════════════════════════════════════\n")
            f.write("        USS REPOSITORY MISSION REPORT       \n")
            f.write("═══════════════════════════════════════════\n\n")
            f.write(f"Captain's Log - Final Entry\n\n")
            f.write("Stardate: 2387.198\n\n")
            f.write("After surviving the cosmic storm, we have:\n")
            f.write("- Reinitialized the GitCore Engine\n")
            f.write("- Established ship's logs\n")
            f.write("- Configured ship identity\n")
            f.write("- Explored parallel branches\n")
            f.write("- Merged experimental repairs\n")
            f.write("- Survived a navigation sabotage\n")
            f.write("- Mastered emergency stashing\n\n")
            f.write("The crew of the USS Repository lives on.\n")
            f.write("Our journey through version control continues.\n\n")
            f.write("End transmission.\n")
            f.write("═══════════════════════════════════════════\n")

    def mission_level_8(self) -> bool:
        steps = {"add": False, "commit": False, "log": False}
        attempts = 0
        max_attempts = 15

        print(f"\n{Colors.DIM}Complete these final steps:{Colors.ENDC}")
        print(f"  1. git add mission_report.txt")
        print(f"  2. git commit -m \"Final mission report\"")
        print(f"  3. git log (to see our complete journey)")

        while not all(steps.values()) and attempts < max_attempts:
            cmd = self.get_command()

            if cmd.lower() == "quit":
                return False
            elif cmd.lower() == "help":
                print(f"\n{Colors.DIM}Steps to complete:{Colors.ENDC}")
                print(f"  [{'✓' if steps['add'] else ' '}] git add mission_report.txt")
                print(f"  [{'✓' if steps['commit'] else ' '}] git commit -m \"message\"")
                print(f"  [{'✓' if steps['log'] else ' '}] git log")
                continue
            elif cmd.lower() == "status":
                print_ship_status(self.hull, self.power, self.crew)
                continue

            success, output = self.run_git(cmd)

            if "git add" in cmd and "mission_report" in cmd:
                if success:
                    steps["add"] = True
                    print_alert("Mission report staged!", "success")
            elif "git commit" in cmd and "-m" in cmd:
                if steps["add"]:
                    if success:
                        steps["commit"] = True
                        print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                        print_alert("Mission report committed to ship's permanent record!", "success")
                        self.repair_ship(hull_rep=10, power_rep=10, crew_rep=10)
                else:
                    print(f"\n{Colors.YELLOW}[LINUS AI]: Stage the file first with 'git add'!{Colors.ENDC}")
            elif cmd.strip() == "git log" or cmd.startswith("git log"):
                steps["log"] = True
                print(f"\n{Colors.GREEN}{output}{Colors.ENDC}")
                print_alert("Journey complete! All commits recorded!", "success")
            else:
                attempts += 1

        return all(steps.values()) and not self.is_ship_destroyed()

    def show_victory(self):
        """Show the victory screen."""
        clear_screen()

        print(f"""{Colors.GREEN}
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║     ███╗   ███╗██╗███████╗███████╗██╗ ██████╗ ███╗   ██╗        ║
    ║     ████╗ ████║██║██╔════╝██╔════╝██║██╔═══██╗████╗  ██║        ║
    ║     ██╔████╔██║██║███████╗███████╗██║██║   ██║██╔██╗ ██║        ║
    ║     ██║╚██╔╝██║██║╚════██║╚════██║██║██║   ██║██║╚██╗██║        ║
    ║     ██║ ╚═╝ ██║██║███████║███████║██║╚██████╔╝██║ ╚████║        ║
    ║     ╚═╝     ╚═╝╚═╝╚══════╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝        ║
    ║                                                                  ║
    ║      █████╗  ██████╗ ██████╗ ██████╗ ███╗   ███╗██████╗ ██╗     ║
    ║     ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗ ████║██╔══██╗██║     ║
    ║     ███████║██║     ██║     ██║   ██║██╔████╔██║██████╔╝██║     ║
    ║     ██╔══██║██║     ██║     ██║   ██║██║╚██╔╝██║██╔═══╝ ██║     ║
    ║     ██║  ██║╚██████╗╚██████╗╚██████╔╝██║ ╚═╝ ██║██║     ███████╗║
    ║     ╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝     ╚══════╝║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
{Colors.ENDC}""")

        print_ship_status(self.hull, self.power, self.crew)

        print(f"""
{Colors.CYAN}╔══════════════════════════════════════════════════════════════════╗
║                      CONGRATULATIONS, CAPTAIN!                    ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  You have successfully completed your Git training and saved     ║
║  the USS Repository!                                              ║
║                                                                   ║
║  GIT COMMANDS MASTERED:                                           ║
║    ✓ git init          - Initialize repositories                 ║
║    ✓ git status        - Check repository status                 ║
║    ✓ git add           - Stage changes                           ║
║    ✓ git commit        - Save changes permanently                ║
║    ✓ git config        - Configure Git settings                  ║
║    ✓ git log           - View commit history                     ║
║    ✓ git branch        - Create branches                         ║
║    ✓ git checkout      - Switch branches/restore files           ║
║    ✓ git merge         - Merge branches                          ║
║    ✓ git diff          - View changes                            ║
║    ✓ git stash         - Temporarily store changes               ║
║                                                                   ║
║  You are now ready for real-world Git operations!                ║
║                                                                   ║
╚══════════════════════════════════════════════════════════════════╝{Colors.ENDC}
        """)

    def show_game_over(self):
        """Show the game over screen."""
        clear_screen()

        print(f"""{Colors.RED}
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║      ██████╗  █████╗ ███╗   ███╗███████╗                         ║
    ║     ██╔════╝ ██╔══██╗████╗ ████║██╔════╝                         ║
    ║     ██║  ███╗███████║██╔████╔██║█████╗                           ║
    ║     ██║   ██║██╔══██║██║╚██╔╝██║██╔══╝                           ║
    ║     ╚██████╔╝██║  ██║██║ ╚═╝ ██║███████╗                         ║
    ║      ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝                         ║
    ║                                                                  ║
    ║      ██████╗ ██╗   ██╗███████╗██████╗                            ║
    ║     ██╔═══██╗██║   ██║██╔════╝██╔══██╗                           ║
    ║     ██║   ██║██║   ██║█████╗  ██████╔╝                           ║
    ║     ██║   ██║╚██╗ ██╔╝██╔══╝  ██╔══██╗                           ║
    ║     ╚██████╔╝ ╚████╔╝ ███████╗██║  ██║                           ║
    ║      ╚═════╝   ╚═══╝  ╚══════╝╚═╝  ╚═╝                           ║
    ║                                                                  ║
    ║              The USS Repository has been lost...                 ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
{Colors.ENDC}""")

        print(f"\n{Colors.YELLOW}Don't give up! Git takes practice. Try again!{Colors.ENDC}")

    def run(self):
        """Main game loop."""
        try:
            self.show_intro()
            self.setup_temp_repo()

            for i, level in enumerate(self.levels):
                self.current_level = i

                # Run level intro
                level["intro"]()

                # Run mission
                success = level["mission"]()

                if not success or self.is_ship_destroyed():
                    self.show_game_over()
                    return

                self.completed_levels.append(level["name"])

                if i < len(self.levels) - 1:
                    print(f"\n{Colors.GREEN}{'═' * 60}")
                    print(f"  CHAPTER COMPLETE: {level['title']}")
                    print(f"{'═' * 60}{Colors.ENDC}")
                    print(f"\n{Colors.YELLOW}Press ENTER to continue to the next chapter...{Colors.ENDC}")
                    input()

            # Victory!
            self.show_victory()

        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}Game interrupted. Thanks for playing!{Colors.ENDC}")
        finally:
            self.cleanup()


def main():
    """Entry point."""
    print(f"{Colors.DIM}Initializing Git Commander...{Colors.ENDC}")

    # Check if Git is installed
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"{Colors.RED}Error: Git is not installed!{Colors.ENDC}")
            sys.exit(1)
    except FileNotFoundError:
        print(f"{Colors.RED}Error: Git is not installed!{Colors.ENDC}")
        sys.exit(1)

    game = GitCommander()
    game.run()


if __name__ == "__main__":
    main()

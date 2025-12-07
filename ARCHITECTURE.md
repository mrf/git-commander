# Git Commander - Architecture

A spaceship-themed game that teaches Git commands through progressive missions.

## Overview

**Git Commander** puts you in the role of Captain of the USS Repository, a starship powered by GitCore technology. After a cosmic storm damages your ship, you must learn Git commands to restore systems and save your crew.

## Game Structure

### Core Loop

```
Show Chapter Intro → Present Mission → Player Executes Commands → Evaluate Success → Update Ship Status → Next Chapter
```

### Ship Status System

Three metrics track your survival:

| Metric | Description | Effect on Gameplay |
|--------|-------------|-------------------|
| Hull Integrity | Physical ship condition | 0% = Ship destroyed |
| Power Systems | Energy reserves | 0% = Systems fail |
| Crew Morale | Team effectiveness | 0% = Mutiny |

- Wrong commands damage the ship
- Successful commands repair/improve status
- Any metric hitting 0% = Game Over

## Chapter Progression

| Ch | Title | Git Commands Taught | Scenario |
|----|-------|---------------------|----------|
| 1 | The Awakening | `git init` | Reinitialize the damaged GitCore engine |
| 2 | The Ship's Log | `git status`, `git add`, `git commit` | Create and save ship status reports |
| 3 | Identity Crisis | `git config`, `git log` | Configure ship identity transponder |
| 4 | Parallel Universes | `git branch`, `git checkout` | Create experimental repair branch |
| 5 | Convergence | `git merge` | Merge successful repairs to main |
| 6 | Time Paradox | `git diff`, `git checkout -- <file>` | Revert sabotaged navigation |
| 7 | Emergency Cache | `git stash`, `git stash pop` | Temporarily save work for emergency |
| 8 | The Final Commit | All commands combined | Complete mission report |

## Technical Design

### Class Structure

```
GitCommander
├── Ship Status (hull, power, crew)
├── Level Management
│   ├── intro_level_N() - Story and instructions
│   └── mission_level_N() - Command validation
├── Git Integration
│   ├── setup_temp_repo() - Create sandbox
│   ├── run_git() - Execute commands
│   └── cleanup() - Remove sandbox
└── UI Methods
    ├── print_ship_status()
    ├── print_alert()
    └── print_command_help()
```

### Temporary Repository

- Creates isolated temp directory for each game session
- Player's Git commands execute in this sandbox
- Automatically cleaned up on exit

### Command Validation

Each level tracks required steps:
```python
steps = {"status": False, "add": False, "commit": False}
# Player input validated against expected commands
# Steps marked complete when correct command executed
```

## Pedagogical Approach

1. **Contextual Learning**: Each Git command solves an in-game problem
2. **Progressive Difficulty**: Commands build on previous knowledge
3. **Immediate Feedback**: Success/failure shown with ship status changes
4. **Safe Practice**: Temporary repos prevent real-world mistakes
5. **Retry-Friendly**: Help command available, multiple attempts allowed

## File Structure

```
git-commander/
├── git_commander.py    # Main game file
└── ARCHITECTURE.md     # This file
```

## Running the Game

```bash
python3 git_commander.py
```

### Requirements

- Python 3.6+
- Git installed and in PATH
- Terminal with ANSI color support

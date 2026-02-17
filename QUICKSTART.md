# JAS Quick Start Guide

Get up and running with JAS in 5 minutes!

## Step 1: Install Dependencies

### On NixOS:
```bash
nix-shell -p python3Packages.textual python3Packages.icalendar python3Packages.python-dateutil python3Packages.click
```

### On other systems:
```bash
pip install textual icalendar python-dateutil click
```

## Step 2: Initialize JAS

```bash
cd /home/john/src/jas
python3 -m jas init
```

This creates:
- Database: `~/.local/share/jas/jas.db`
- Notes folder: `~/jas-notes/`

## Step 3: (Optional) Load Demo Data

```bash
python3 create_demo_data.py
```

This creates example:
- 3 Epics (active projects)
- 11 Tasks (various priorities)
- 4 Time sessions
- 3 Notes

## Step 4: Launch the TUI

```bash
python3 -m jas run
```

## Quick Navigation

Once in the TUI:
- Press `d` for Dashboard (overview)
- Press `e` for Epics (long-term projects)
- Press `t` for Tasks (with priorities)
- Press `m` for Time Manager (get recommendations!)
- Press `q` to quit

## Try These CLI Commands

```bash
# List all tasks
python3 -m jas tasks

# List only P0 (critical) tasks
python3 -m jas tasks -p 0

# See active epics
python3 -m jas epics

# Get a work recommendation
python3 -m jas recommend

# View productivity stats
python3 -m jas stats

# Search for something
python3 -m jas search "website"
```

## First Tasks to Try

### In the TUI:

1. **Create an Epic** (Press `e`, then `n`):
   - Title: "Learn JAS"
   - Description: "Master the JAS productivity system"
   - Current Goal: "Complete the quick start guide"
   - Status: Active

2. **Create a Task** (Press `t`, then `n`):
   - Title: "Read user guide"
   - Priority: P1
   - Status: Todo

3. **Get a Recommendation** (Press `m`):
   - Click "Get Recommendation"
   - See what JAS suggests you work on
   - Click "Start Session" to begin a 30-minute work session

4. **Check the Dashboard** (Press `d`):
   - See overview of your work
   - View active epics, high-priority tasks
   - See current session if running

## Configure JAS (Optional)

```bash
# Create config file
python3 -m jas config --create-example

# Edit config
vim ~/.config/jas/config.toml
# or
nano ~/.config/jas/config.toml
```

Configuration options:
- Set your preferred text editor
- Add calendar sources (iCal files)
- Adjust session durations
- Enable/disable notifications

## Next Steps

- Read [USER_GUIDE.md](USER_GUIDE.md) for comprehensive documentation
- Check [README.md](README.md) for feature overview
- See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for architecture details

## Common Workflows

### Daily Workflow:
1. Launch JAS: `python3 -m jas run`
2. Check Dashboard (`d`)
3. Open Time Manager (`m`)
4. Get recommendation
5. Start session
6. Work for 30 minutes
7. Complete session with notes
8. Repeat!

### Weekly Planning:
1. Review stats: `python3 -m jas stats --days 7`
2. Update epic goals (Press `e`)
3. Create tasks for the week (Press `t`)
4. Set priorities (P0 for urgent, P1 for important)

## Tips

- **Priorities**:
  - P0 = Urgent/Critical (do today!)
  - P1 = Important (this week)
  - P2 = Medium (sometime soon)
  - P3 = Low (someday/maybe)

- **Use Time Manager**: Let JAS recommend what to work on based on your priorities and calendar

- **Take Notes**: Press `n` in any detail view to add notes about your work

- **Trust the System**: Mark things done when complete, JAS will track your productivity

## Help & Documentation

- Quick help: Read this file
- User guide: [USER_GUIDE.md](USER_GUIDE.md)
- CLI help: `python3 -m jas --help`
- Command help: `python3 -m jas <command> --help`

## Troubleshooting

**Can't find jas module?**
- Make sure you're in the `/home/john/src/jas` directory
- Or install with: `pip install -e .`

**Database not found?**
- Run: `python3 -m jas init`

**Notes won't open?**
- Set editor in config: `~/.config/jas/config.toml`
- Or set EDITOR env variable: `export EDITOR=vim`

## You're Ready!

JAS is now set up and ready to help you manage your time and tasks effectively.

Press `python3 -m jas run` and start being productive! 🚀

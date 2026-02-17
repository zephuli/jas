# 🎯 Focus Mode - Deep Work Interface

## What Changed

JAS now launches directly into **Focus Mode** - a distraction-free, single-task view that shows you exactly what to work on right now.

### Before (List-Heavy)
```
┌─ Tasks ───────────────────────┐
│ P0 [todo] Fix bug             │
│ P0 [todo] Deploy patch        │
│ P1 [todo] Design homepage     │
│ P1 [todo] Set up CI/CD        │
│ P2 [todo] Write blog post     │
│ ...                           │
└───────────────────────────────┘
```
**Problem**: Overwhelming, scattered, too much info

### After (Focus-Driven)
```
┌────────────────────────────────────────────┐
│           🎯 FOCUS MODE                    │
│        📋 P0 TASK                          │
│                                            │
│     Fix production bug in auth system      │
│                                            │
│   Critical bug causing login failures      │
│                                            │
│   Reason: P0 - Critical Priority           │
│   Estimated: 30 minutes                    │
│                                            │
│   ⏱️  30:00 remaining                      │
│   [██████████░░░░░░░░░░░] 50%             │
│                                            │
│   [▶ Start]  [✓ Done]  [→ Next]          │
│                                            │
│ Space: Start/Stop | D: Done | N: Next     │
└────────────────────────────────────────────┘
```
**Solution**: Clean, focused, actionable

---

## Features

### 1. **Single-Task Focus** 🎯
- Shows ONE thing to work on
- No distracting lists
- Clear visual hierarchy
- Immersive deep work experience

### 2. **Smart Recommendations** 🧠
- Automatic priority sorting:
  - 📅 Calendar meetings (highest)
  - 📋 P0 critical tasks
  - 🎯 Active epic work
  - 📋 P1 important tasks
  - ☕ Break time

### 3. **Live Timer** ⏱️
- Visual countdown timer
- Progress bar animation
- Overtime warnings
- Pomodoro-style sessions (30 min default)

### 4. **Quick Actions** ⚡
- `Space` - Start/Stop session
- `D` - Mark task done
- `N` - Next recommendation
- `Enter` - Start session
- `Esc` - Back to menus

### 5. **Task Type Icons** 📌
- 📅 Calendar events
- 📋 Tasks (with priority)
- 🎯 Epic work
- ☕ Break time

---

## Navigation

### Launch JAS
```bash
python3 -m jas run
```
**Launches directly into Focus Mode** ✨

### Keyboard Shortcuts

**Focus Mode:**
- `Space` - Start/Stop current session
- `D` - Mark current task as done
- `N` - Skip to next recommendation
- `Enter` - Start session
- `Esc` - Exit focus mode

**Global:**
- `F` - Focus Mode (from anywhere)
- `D` - Dashboard (overview)
- `T` - Tasks (list view)
- `E` - Epics (list view)
- `C` - Calendar
- `M` - Time Manager (old view)
- `Q` - Quit

---

## Workflow

### 1. **Start Your Day**
```bash
python3 -m jas run
```
Focus Mode shows your top priority automatically.

### 2. **Work on Current Task**
- Read the task description
- Press `Space` to start timer
- Work for 30 minutes (or until done)
- Timer counts down with progress bar

### 3. **Complete Task**
- Press `D` to mark done
- Or press `Space` to stop session
- Automatically shows next recommendation

### 4. **Review Progress**
- Press `Esc` then `D` for dashboard
- See stats: P0 tasks, active epics, completed today
- Return to focus: Press `F`

---

## Examples

### Working on P0 Task
```
🎯 FOCUS MODE
📋 P0 TASK

Fix production bug in auth system

Critical bug causing login failures

Reason: P0 - Critical Priority
Estimated: 30 minutes

⏱️  28:43 remaining
[████████████░░░░░░░░░░] 60%

[⏸ Stop]  [✓ Done]  [→ Next]
```

### Working on Epic
```
🎯 FOCUS MODE
🎯 EPIC

Work on: Build Personal Website

Complete homepage design and implement responsive layout

Reason: Active Epic
Estimated: 30 minutes

⏱️  30:00 remaining
[░░░░░░░░░░░░░░░░░░░░] 0%

[▶ Start]  [✓ Done]  [→ Next]
```

### Break Time
```
🎯 FOCUS MODE
☕ BREAK TIME

Take a break

No urgent tasks. Consider planning or taking a break.

Reason: No urgent work
Estimated: 30 minutes

[▶ Start]  [→ Next]
```

---

## Benefits

### 🧘 **Reduced Cognitive Load**
- One decision: work on this
- No overwhelming lists
- Clear next action

### ⚡ **Faster Task Switching**
- Press `D` to complete
- Automatically shows next task
- No navigation needed

### 📊 **Better Time Tracking**
- Built-in session timer
- Automatic time logging
- Progress visualization

### 🎯 **Improved Focus**
- Distraction-free interface
- Single-task mindset
- Pomodoro technique built-in

### 💪 **Motivation**
- Visual progress bar
- Completion satisfaction
- Clear accomplishments

---

## Tips

### 1. **Trust the System**
Don't second-guess the recommendation. It's based on:
- Calendar conflicts
- Task priorities
- Epic continuity
- Intelligent sorting

### 2. **Use Keyboard Shortcuts**
- `Space` is your friend (start/stop)
- `D` for quick completion
- Stay in flow, no mouse needed

### 3. **Take Breaks**
When Focus Mode shows "Break Time", actually take one!
- Stretch
- Hydrate
- Rest eyes

### 4. **Review at End of Day**
- Press `Esc` → `D` for dashboard
- Check completion stats
- Feel accomplished!

### 5. **Adjust Session Length**
Edit `~/.config/jas/config.toml`:
```toml
[time_manager]
session_duration_minutes = 45  # or 25, 50, etc.
```

---

## Technical Details

### Session Lifecycle
1. **Get Recommendation** - Scheduler analyzes priorities
2. **Start Session** - Creates TimeSession record
3. **Track Progress** - Updates every second
4. **Complete** - Saves to database, gets next recommendation

### Recommendation Algorithm
```
IF calendar event in progress:
    RETURN event
ELSE IF P0 tasks exist:
    RETURN highest P0
ELSE IF active epic:
    RETURN epic work
ELSE IF P1 tasks exist:
    RETURN highest P1
ELSE:
    RETURN break
```

### Database Impact
- Each session creates one `time_sessions` record
- Task completion updates `tasks.completed_at`
- Minimal overhead, fast queries

---

## Comparison: Focus Mode vs List View

| Feature | List View | Focus Mode |
|---------|-----------|------------|
| **Cognitive Load** | High (many items) | Low (one item) |
| **Decision Time** | Slow (must choose) | Instant (pre-decided) |
| **Distractions** | Many visible | None |
| **Session Tracking** | Manual | Automatic |
| **Visual Appeal** | Text-heavy | Clean, modern |
| **Keyboard Flow** | Multiple steps | Single key |
| **Motivation** | Low | High (progress bar) |
| **Mobile-Friendly** | No | Yes (simple layout) |

---

## FAQ

**Q: Can I still see task lists?**
A: Yes! Press `T` for tasks, `E` for epics. Focus Mode is the default, but all views are still accessible.

**Q: What if I want a different task?**
A: Press `N` for next recommendation, or `Esc` → `T` to browse manually.

**Q: Does it work with calendar?**
A: Yes! Calendar meetings get highest priority and show in Focus Mode.

**Q: Can I customize the timer?**
A: Yes, edit session duration in `~/.config/jas/config.toml`

**Q: What about the old Time Manager?**
A: Still available via `M` key, but Focus Mode is the new recommended way.

---

## Roadmap

### Planned Enhancements
- [ ] Recommendation queue (see next 3 tasks)
- [ ] Ambient sounds/music integration
- [ ] Distraction blocking
- [ ] Session streaks (gamification)
- [ ] Voice announcements
- [ ] Mobile companion app (focus view only)

---

## Philosophy

**Less is More**

Focus Mode embodies the principle that the best productivity tool gets out of your way and shows you exactly what to do next.

**Single-Tasking > Multi-Tasking**

Research shows focus on one task is far more effective than juggling many. Focus Mode enforces this.

**Visual Clarity**

Clean design, clear hierarchy, minimal text. Your brain processes information faster.

**Keyboard-First**

Every action is one keystroke away. Flow state maintained.

---

**Enjoy your focused work! 🎯**

Press `python3 -m jas run` and start being productive!

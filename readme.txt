Perfect 👍
Below is a **complete, start-to-finish Cheat Engine guide specifically for PES 2019 Master League**, written so you can **create your own `.CT` trainer file** for **infinite budget + forced Beginner difficulty during season simulation**.

This is **offline-only**, **single-player**, and **personal use**.

---

# 🔧 COMPLETE CHEAT ENGINE GUIDE

### PES 2019 PC – Master League Trainer (.CT)

---

## 🧰 REQUIREMENTS

1. **PES 2019 PC (Steam version recommended)**
2. **Cheat Engine 7.5+**
3. Administrator access (important)
4. Master League save loaded

---

## ⚠️ IMPORTANT RULES (READ FIRST)

* Always **load Master League save before scanning**
* Don’t scan in menus
* Don’t alt-tab excessively during scans
* Back up your ML save file before testing

Save location:

```
Documents\KONAMI\eFootball PES 2019\save
```

---

# PART 1 — INFINITE TRANSFER BUDGET

---

## STEP 1️⃣ Attach Cheat Engine

1. Open **PES 2019**
2. Load **Master League**
3. Open **Cheat Engine**
4. Click **Select Process**
5. Attach to:

```
pes2019.exe
```

---

## STEP 2️⃣ First Scan (Transfer Budget)

1. Go to:

```
Master League → Office → Budget
```

2. Note your **Transfer Budget** (example: `52,000,000`)
3. In Cheat Engine:

   * Value Type → `4 Bytes`
   * Scan Type → `Exact Value`
   * Value → `52000000`
4. Click **First Scan**

---

## STEP 3️⃣ Narrow It Down

1. Spend money (offer a player)
2. New budget appears (example: `47,000,000`)
3. Enter new value
4. Click **Next Scan**
5. Repeat until **1–3 addresses remain**

---

## STEP 4️⃣ Test the Correct Address

1. Double-click remaining address → add to table
2. Change value to:

```
999999999
```

3. Return to PES
4. If budget updates instantly → **correct address**

---

## STEP 5️⃣ Freeze the Value

* Tick **Freeze**
* Spend money
* Budget stays infinite ✅

---

## STEP 6️⃣ Pointer Scan (VERY IMPORTANT)

This prevents losing the cheat after restart.

1. Right-click address → **Pointer scan for this address**
2. Default settings → OK
3. Save pointer map (`transfer_budget.ptr`)
4. Restart PES
5. Reload ML
6. Rescan pointer map
7. Keep rescanning until **stable pointer remains**

---

# PART 2 — INFINITE SALARY BUDGET

Repeat **Part 1** steps but use **Salary Budget** value.

📌 Tip:

* Sometimes stored as **Float**
* If `4 Bytes` fails → try `Float`

Freeze after finding.

---

# PART 3 — FORCE BEGINNER DIFFICULTY (SEASON SIM)

---

## STEP 1️⃣ Prepare Difficulty

1. Go to:

```
Settings → Difficulty → Beginner
```

2. Confirm

---

## STEP 2️⃣ Scan Difficulty Value

1. Cheat Engine:

   * Value Type → `4 Bytes`
   * Scan Type → `Exact Value`
   * Value → `0`
2. Click **First Scan**

---

## STEP 3️⃣ Change Difficulty

1. Change difficulty to **Regular**
2. Value should now be `2`
3. Click **Next Scan**

Repeat with:

* Professional → `3`
* Superstar → `5`

Until **1 address remains**

---

## STEP 4️⃣ Freeze Difficulty

1. Add address to table
2. Set value = `0`
3. Tick **Freeze**

Now:

* Simulated matches run on **Beginner AI**
* PES cannot override it during season advance

---

# PART 4 — AUTO-FORCE DIFFICULTY (LUA SCRIPT)

This makes the trainer robust.

---

## STEP 1️⃣ Open Lua Engine

In Cheat Engine:

```
Table → Show Cheat Table Lua Script
```

---

## STEP 2️⃣ Insert Script (Template)

```lua
if difficultyTimer ~= nil then
  difficultyTimer.destroy()
end

local DIFFICULTY_ADDR = 0xXXXXXXXX  -- replace with your address

difficultyTimer = createTimer(nil)
difficultyTimer.Interval = 100
difficultyTimer.OnTimer = function()
  writeInteger(DIFFICULTY_ADDR, 0)
end
difficultyTimer.Enabled = true
```

📌 Replace `0xXXXXXXXX` with your found difficulty address.

---

## STEP 3️⃣ Test

1. Start simulating matches
2. Change difficulty in settings
3. It snaps back to Beginner automatically ✅

---

# PART 5 — OPTIONAL: SPEED UP SEASON SIM

1. In Cheat Engine:

   * Enable **Speedhack**
2. Set speed to:

```
5.0 – 10.0
```

⚠️ Don’t exceed 10 (can break logic)

---

# PART 6 — CREATE HOTKEYS

1. Right-click cheat
2. Set Hotkeys

   * F1 → Infinite Transfer
   * F2 → Infinite Salary
   * F3 → Beginner Difficulty

---

# PART 7 — SAVE AS .CT TRAINER

1. File → Save
2. Name:

```
PES2019_MasterLeague_Trainer.ct
```

(Optional)

* Add comments
* Group cheats
* Add descriptions

---

# PART 8 — FINAL CHECKLIST

✅ Infinite transfer budget
✅ Infinite salary budget
✅ Beginner difficulty in season sim
✅ Persistent after restart
✅ Offline & safe

---

## 🔒 SAFETY TIPS

* Disable cheats before saving ML
* Don’t freeze values during cutscenes
* Backup saves weekly

---

## NEXT I CAN HELP YOU WITH

* 🎮 Full **standalone trainer (.exe)**
* 🧠 **Pointer scanning shortcuts**
* 🧪 Fix crashes / weird ML behavior
* 🖥️ Professional trainer UI
* ⚙️ Editing morale, form, team spirit

Just tell me what you want next 😎

title: What Am I Doing?
category: WAID · Flask & SQLite
order: 3
app: /waid/
app_name: WAID
cover: waid
summary: Why dragging a task up one row also moves the timer, and what I learnt from trying to account for five missing seconds.

I can spend an entire afternoon working on a report, get to five o’clock and still have exactly one item on my to-do list. Finish the report.

I have ADHD. Keeping a record of my time helps me stay accountable, but remembering to keep a record of my time is, unfortunately, another task.

So I wrote WAID. The name is also the question I’m usually trying to answer when I open it.

## The report I still haven’t finished

**Use a made-up address and sample tasks in the demo.** Anyone who enters the same address can read and edit that list.

1. Add “Finish the report” and “Find out why the figures have changed”.
2. Press Start. After a few seconds move the investigation to the top.
3. Mark the investigation Done, wait a moment, then Pause and open Summary.

The report’s total includes both spells of work. The investigation gets its own row. You only had to press Start once.

In my case, finding out why a figure changed can quite reasonably take up the entire afternoon. Come five o’clock, the unchecked box next to “Finish the report” is still sitting there looking at me. Being able to account for the investigation makes a difference to how I feel about the day and how much time I allow for the next report.

## What does the top row mean?

In the original Replit app I used Sortable to let me drag rows around, HTMX to replace bits of the table and Flask to save the order in SQLite. I gave the first task a priority of zero. The browser went round the table once a second and incremented the timer on that row if the Working switch was on.

This makes a slightly peculiar assumption. The most important thing on my list and the thing I’m doing right now are the same thing.

They very often aren’t. To use WAID I have to put what I’m actually doing at the top, even if it’s a distraction. I find that tiny moment of having to admit what I’m up to quite useful. Sometimes I decide the diversion is worth it. Sometimes I go back to the report.

## Where five seconds can go missing

I left myself a fairly good clue in the original JavaScript.

```javascript
ping_time(task_id,seconds) // we dont use seconds but send anyway for debug uses
```

Every time a task’s counter reached a multiple of five, the browser sent the value to Flask. Flask ignored it and added five seconds to the task total and to that day’s entry.

Suppose I spent four seconds on a task, then refreshed the page. I’d seen those four seconds on screen. The database had yet to hear about any of them. And if the browser was busy and ran a timer callback late, counting callbacks gave me a rather approximate clock.

The version here measures elapsed time. The order of these two lines in `change()` matters more to me than the clock display.

```javascript
accountTime();
action();
```

Work out who was at the top **before** moving the rows. Get that backwards and the task I’ve just started gets credit for finishing the previous one. If I’m working across midnight, the timer also splits the elapsed time between the two dates.

## One list, two windows

I wanted the public demo to be easy to try. The email address selects a shared list, and the server stores a version number alongside it. If I open version 8 in two tabs and save a change in one, the other tab is now trying to update a row that no longer exists in that state.

```sql
UPDATE users SET tasks = ?, version = version + 1
WHERE email = ? AND version = ?
```

If that updates zero rows, Flask returns a conflict and asks me to reload. I’d lose the unsaved edit in that tab, but I’d keep the newer list. For something I built precisely because I struggle to reconstruct my afternoon from memory, quietly overwriting the afternoon would be a fairly spectacular own goal.

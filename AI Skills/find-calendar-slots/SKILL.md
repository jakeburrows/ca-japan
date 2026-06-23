---
name: find-calendar-slots
description: Find open 1-hour-or-longer meeting candidate slots from the user's connected Google Calendar and return them in Japanese 日程候補 format. Use when the user asks for availability, calendar openings, 候補日時, 日程候補, 1-hour slots, or client/internal meeting time options, especially when Japanese public holidays, out-of-office events, and Meltwater internal attendee exceptions must be handled.
---

# Find Calendar Slots

## Purpose

Use this skill to inspect the user's Google Calendar and return ready-to-paste Japanese meeting candidate blocks.

The final answer must prioritize usable availability over explanation. Do not include raw calendar dumps.

## Defaults

Use the user's explicit request first. If details are missing, apply these defaults:

- Timezone: `Asia/Tokyo`.
- Candidate length: at least 1 hour.
- Search window: the next 6 Japanese business days starting tomorrow.
- Working hours: `10:00-18:00`.
- Lunch exclusion: `12:00-13:00`.
- Calendar: the user's primary Google Calendar, unless the user names another calendar.

If the user asks for a different duration, date range, timezone, or working hours, override these defaults.

## Internal Meeting Exception

If the meeting is internal and the only other required attendees are from this allowlist, candidate slots may be proposed using the user's own availability first:

- `yuji.sasaki@meltwater.com`
- `younkyung.jeon@meltwater.com`
- `yohei.izumi@meltwater.com`

If the user asks to coordinate with any other attendee, check that attendee's availability too when their calendar ID is available. Do not assume external guests are flexible.

## Workflow

1. Normalize the requested date range into explicit RFC3339 start and end datetimes in `Asia/Tokyo`.
2. Check the user's busy windows with Google Calendar availability for the bounded range.
3. Search the user's calendar in the same bounded range for out-of-office signals:
   - event type `outOfOffice`
   - titles or descriptions containing `OOO`, `Out of office`, `不在`, `休暇`, `有給`, `PTO`, `休み`
4. Exclude Japanese public holidays:
   - Prefer reading the Google public holiday calendar for Japan if available, commonly `ja.japanese#holiday@group.v.calendar.google.com`.
   - If that calendar is unavailable, verify holidays from a current reliable source before returning dates.
   - Never list a date if holiday status is uncertain and likely relevant.
5. Build candidate windows by subtracting busy windows, OOO windows, holidays, weekends, and lunch from the working-hours window.
6. Keep only free windows of at least 60 minutes.
7. Merge adjacent free hours into continuous windows. If a day is open from `14:00` to `18:00`, output `14:00-18:00`, not four separate one-hour slots.
8. Omit dates with no valid slots. Omit all-day OOO dates entirely.
9. Return at most 6 dates with valid candidate windows.
10. Return the final block only, unless there is a blocker or uncertainty the user must know.

## Output Format

Return candidates exactly in this Japanese structure. Always include `【日程候補】` as the first line.

```text
【日程候補】
・6月24日（水）14:00-18:00
・6月25日（木）13:00-14:00、15:00-16:00、17:00-18:00
```

Formatting rules:

- Use Japanese weekday labels: `月`, `火`, `水`, `木`, `金`, `土`, `日`.
- Use `M月D日（曜）` with no leading zero.
- Use 24-hour `HH:MM-HH:MM`.
- Separate multiple windows on the same date with `、`.
- Do not include timezone text in the candidate block unless the user asks or the timezone is not JST.
- Do not include dates that are weekends, Japanese public holidays, or all-day OOO.
- If no valid slots exist, still include `【日程候補】` first, then say `条件に合う日程候補は見つかりませんでした。`

## Quality Checks

Before answering, verify:

- Each listed window is at least 60 minutes.
- Longer continuous free windows are merged.
- No date is a Japanese public holiday.
- No date has all-day OOO.
- Lunch is not included unless the user explicitly allowed it.
- Output starts with `【日程候補】`.
- Output contains no more than 6 candidate dates.
- Output contains only candidate slots or a concise blocker.

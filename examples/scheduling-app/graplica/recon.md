# Recon map: AcmeCal Scheduling (Web)

Scope: Public booking links, host availability rules, and guest slot confirmation.
For: Small service teams tired of per-seat pricing jumps.
Date: 2026-12-02

## Core loop

Host publishes an event type link -> guest selects an open time in their own timezone -> booking is confirmed with calendar invite and reminder.

## Screens

| ID | screen | route | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| S01 | Public booking page | `/u/:slug` | Pick date and slot | Calendar, SlotList, TimezonePicker | empty, loading, filled, error |
| S02 | Guest details form | `/u/:slug/book` | Collect guest info | Form, Input, Button | default, validation error, submitting |
| S03 | Booking confirmed | `/u/:slug/confirmed` | Confirm and add to calendar | SummaryCard, ActionLinks | confirmed, cancelled |

## Size

Screens 3 (MVP slice), flows 2, entities 3. Size: S (weekend fast-track).

# Synthetic scheduling demo build

Open confirm.html and select America/New_York. For the included appointment
the guest sees 3 December at 18:30 and the host sees 4 December at 00:30.
Changing to Europe/Istanbul displays 4 December at 02:30. Confirming shows
the selected time and zone. Opening the file directly previews only. Starting booking_server.py enables durable SQLite reservations. The booking_acceptance.py suite checks distinct and repeated concurrent requests, team isolation and retries after a server restart.
The separate booking-states.html file demonstrates form states for design review.

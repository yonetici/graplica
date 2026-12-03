// Both display values refer to the same appointment, even across date boundaries.
const appointment = new Date("2026-12-03T23:30:00Z");
const zone = document.getElementById("zone");
const statusMessage = document.getElementById("status");

function appointmentTime(timeZone) {
  return new Intl.DateTimeFormat("en-GB", {
    timeZone, dateStyle: "full", timeStyle: "short"
  }).format(appointment);
}

function showTimes() {
  document.getElementById("guest").textContent = appointmentTime(zone.value);
  document.getElementById("host").textContent = appointmentTime("Europe/Belgrade");
  statusMessage.textContent = "";
}

zone.addEventListener("change", showTimes);
const confirmButton = document.getElementById("confirm");
const link = new URLSearchParams(location.hash.slice(1));
const token = link.get("token");
confirmButton.textContent = token ? "Reserve appointment" : "Preview confirmation";
const storageKey = "slotwise:" + link.get("team") + ":" + appointment.toISOString();
confirmButton.addEventListener("click", async () => {
  const displayTime = appointmentTime(zone.value) + " (" + zone.value + ")";
  if (!token) {
    statusMessage.textContent = "Preview only: " + displayTime;
    return;
  }
  confirmButton.disabled = true;
  zone.disabled = true;
  try {
    let key = sessionStorage.getItem(storageKey);
    if (!key) {
      key = crypto.randomUUID();
      sessionStorage.setItem(storageKey, key);
    }
    const response = await fetch("/api/reservations/" + key, {
      method: "PUT",
      headers: { Authorization: "Bearer " + token, "X-Appointment-UTC": appointment.toISOString() }
    });
    const result = await response.json();
    statusMessage.textContent = response.ok
      ? "Reservation " + result.receipt + " confirmed for " + displayTime
      : result.error;
  } catch {
    statusMessage.textContent = "Confirmation unavailable. Retry to check this reservation.";
  } finally {
    confirmButton.disabled = false;
    zone.disabled = false;
  }
});
showTimes();

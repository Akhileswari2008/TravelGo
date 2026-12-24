/* ==========================================================================
   TravelGo - Frontend Interactivity (static/js/script.js)
   Team Name: Pathbreakers
   ========================================================================== */

(function () {
  "use strict";

  function formatINR(amount) {
    const num = Math.round(Number(amount) || 0);
    return "₹" + num.toLocaleString("en-IN");
  }

  /* ------------------------------------------------------------------------
     1. Homepage Hero Search Tab Switcher
     ------------------------------------------------------------------------ */
  function initHeroTabs() {
    const tabBtns = document.querySelectorAll(".search-tab-btn");
    const panes = document.querySelectorAll(".search-pane");
    if (!tabBtns.length || !panes.length) return;

    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-tab");
        tabBtns.forEach((b) => b.classList.remove("active"));
        panes.forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        const activePane = document.querySelector(`.search-pane[data-pane="${target}"]`);
        if (activePane) activePane.classList.add("active");
      });
    });
  }

  /* ------------------------------------------------------------------------
     2. Swap Origin & Destination Inputs
     ------------------------------------------------------------------------ */
  function initSwapButtons() {
    document.querySelectorAll("[data-swap-from]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const fromSel = btn.getAttribute("data-swap-from");
        const toSel = btn.getAttribute("data-swap-to");
        const fromInput = document.querySelector(fromSel);
        const toInput = document.querySelector(toSel);
        if (fromInput && toInput) {
          const temp = fromInput.value;
          fromInput.value = toInput.value;
          toInput.value = temp;
        }
      });
    });
  }

  /* ------------------------------------------------------------------------
     3. Date Pairing (Check-out must be after Check-in)
     ------------------------------------------------------------------------ */
  function initDatePairings() {
    document.querySelectorAll('input[data-role="check-in"]').forEach((checkIn) => {
      const form = checkIn.closest("form");
      if (!form) return;
      const checkOut = form.querySelector('input[data-role="check-out"]');
      if (!checkOut) return;

      const syncMin = () => {
        if (!checkIn.value) return;
        const ciDate = new Date(checkIn.value + "T00:00:00");
        if (isNaN(ciDate.getTime())) return;
        ciDate.setDate(ciDate.getDate() + 1);
        const minOut = ciDate.toISOString().split("T")[0];
        checkOut.min = minOut;
        if (!checkOut.value || checkOut.value <= checkIn.value) {
          checkOut.value = minOut;
        }
        checkOut.dispatchEvent(new Event("change"));
      };

      checkIn.addEventListener("change", syncMin);
    });
  }

  /* ------------------------------------------------------------------------
     4. Password Visibility Toggle & Confirm Match Helper
     ------------------------------------------------------------------------ */
  function initPasswordHelpers() {
    document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const input = document.querySelector(btn.getAttribute("data-toggle-password"));
        if (!input) return;
        const icon = btn.querySelector("i");
        if (input.type === "password") {
          input.type = "text";
          if (icon) {
            icon.classList.remove("fa-eye");
            icon.classList.add("fa-eye-slash");
          }
        } else {
          input.type = "password";
          if (icon) {
            icon.classList.remove("fa-eye-slash");
            icon.classList.add("fa-eye");
          }
        }
      });
    });

    const pwd = document.getElementById("reg-password");
    const confirmPwd = document.getElementById("reg-confirm-password");
    const feedback = document.getElementById("password-match-feedback");
    if (pwd && confirmPwd && feedback) {
      const checkMatch = () => {
        if (!confirmPwd.value) {
          feedback.textContent = "";
          confirmPwd.classList.remove("is-valid", "is-invalid");
          return;
        }
        if (pwd.value === confirmPwd.value) {
          feedback.textContent = "Passwords match.";
          feedback.className = "form-text text-success fw-semibold";
          confirmPwd.classList.add("is-valid");
          confirmPwd.classList.remove("is-invalid");
        } else {
          feedback.textContent = "Passwords do not match yet.";
          feedback.className = "form-text text-danger fw-semibold";
          confirmPwd.classList.add("is-invalid");
          confirmPwd.classList.remove("is-valid");
        }
      };
      pwd.addEventListener("input", checkMatch);
      confirmPwd.addEventListener("input", checkMatch);
    }
  }

  /* ------------------------------------------------------------------------
     5. Interactive Bus Seat Selection Map + Live Price Summary
     ------------------------------------------------------------------------ */
  function initBusSeatMap() {
    const mapContainer = document.getElementById("bus-seat-map");
    if (!mapContainer) return;

    const tripId = mapContainer.getAttribute("data-trip-id");
    const unitPrice = Number(mapContainer.getAttribute("data-unit-price")) || 0;
    const maxSeats = 6;

    const hiddenInput = document.getElementById("selected-seats-input");
    const displaySeats = document.getElementById("summary-selected-seats");
    const displayCount = document.getElementById("summary-seat-count");
    const displayTotal = document.getElementById("summary-total-amount");
    const seatWarning = document.getElementById("seat-warning");
    const dateInput = document.getElementById("booking-travel-date");
    const seatButtons = mapContainer.querySelectorAll(".seat-btn");

    let selectedSeats = [];
    if (hiddenInput && hiddenInput.value.trim()) {
      selectedSeats = hiddenInput.value
        .split(",")
        .map((s) => s.trim().toUpperCase())
        .filter(Boolean);
    }

    function showWarning(msg) {
      if (!seatWarning) return;
      if (msg) {
        seatWarning.textContent = msg;
        seatWarning.classList.remove("d-none");
      } else {
        seatWarning.textContent = "";
        seatWarning.classList.add("d-none");
      }
    }

    function renderSummary() {
      if (hiddenInput) hiddenInput.value = selectedSeats.join(",");
      if (displaySeats) {
        displaySeats.textContent = selectedSeats.length
          ? selectedSeats.join(", ")
          : "None selected";
      }
      if (displayCount) displayCount.textContent = String(selectedSeats.length);
      if (displayTotal) displayTotal.textContent = formatINR(selectedSeats.length * unitPrice);

      seatButtons.forEach((btn) => {
        const seatId = btn.getAttribute("data-seat");
        if (selectedSeats.includes(seatId) && !btn.disabled) {
          btn.classList.add("selected");
        } else {
          btn.classList.remove("selected");
        }
      });
    }

    seatButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        if (btn.disabled) return;
        const seatId = btn.getAttribute("data-seat");
        showWarning("");

        if (selectedSeats.includes(seatId)) {
          selectedSeats = selectedSeats.filter((s) => s !== seatId);
        } else {
          if (selectedSeats.length >= maxSeats) {
            showWarning(`You can select up to ${maxSeats} seats in a single booking.`);
            return;
          }
          selectedSeats.push(seatId);
        }
        renderSummary();
      });
    });

    // Reload booked seats live from Flask API when journey date changes
    if (dateInput && tripId) {
      dateInput.addEventListener("change", () => {
        const newDate = dateInput.value;
        if (!newDate) return;
        fetch(`/api/booked-seats/${encodeURIComponent(tripId)}?travel_date=${encodeURIComponent(newDate)}`)
          .then((res) => (res.ok ? res.json() : null))
          .then((data) => {
            if (!data || !Array.isArray(data.booked_seats)) return;
            const bookedSet = new Set(data.booked_seats);
            seatButtons.forEach((btn) => {
              const seatId = btn.getAttribute("data-seat");
              if (bookedSet.has(seatId)) {
                btn.disabled = true;
                btn.classList.add("booked");
                btn.classList.remove("selected");
                btn.title = `Seat ${seatId} (Booked)`;
              } else {
                btn.disabled = false;
                btn.classList.remove("booked");
                btn.title = `Seat ${seatId} (Available)`;
              }
            });
            const removed = selectedSeats.filter((s) => bookedSet.has(s));
            selectedSeats = selectedSeats.filter((s) => !bookedSet.has(s));
            if (removed.length) {
              showWarning(`Seat(s) ${removed.join(", ")} are already booked on ${newDate} and were unselected.`);
            } else {
              showWarning("");
            }
            renderSummary();
          })
          .catch(() => {
            // Silent fallback; server always re-validates on POST
          });
      });
    }

    renderSummary();
  }

  /* ------------------------------------------------------------------------
     6. Dynamic Booking Price Summary (Flights, Trains, Hotels)
     ------------------------------------------------------------------------ */
  function initBookingPriceCalculators() {
    const calcBox = document.getElementById("dynamic-price-calc");
    if (!calcBox) return;

    const category = calcBox.getAttribute("data-category");
    const unitEl = document.getElementById("summary-unit-price");
    const qtyEl = document.getElementById("summary-qty-label");
    const totalEl = document.getElementById("summary-total-amount");

    if (category === "flight") {
      const unitPrice = Number(calcBox.getAttribute("data-unit-price")) || 0;
      const paxSelect = document.getElementById("booking-passengers");
      const update = () => {
        const pax = paxSelect ? Math.max(1, Number(paxSelect.value) || 1) : 1;
        if (unitEl) unitEl.textContent = formatINR(unitPrice);
        if (qtyEl) qtyEl.textContent = `${pax} passenger${pax > 1 ? "s" : ""}`;
        if (totalEl) totalEl.textContent = formatINR(unitPrice * pax);
      };
      if (paxSelect) paxSelect.addEventListener("change", update);
      update();
    } else if (category === "train") {
      const classSelect = document.getElementById("booking-train-class");
      const paxSelect = document.getElementById("booking-passengers");
      const update = () => {
        let price = Number(calcBox.getAttribute("data-unit-price")) || 0;
        let clsLabel = "";
        if (classSelect && classSelect.selectedOptions.length) {
          const opt = classSelect.selectedOptions[0];
          price = Number(opt.getAttribute("data-price")) || price;
          clsLabel = opt.value;
        }
        const pax = paxSelect ? Math.max(1, Number(paxSelect.value) || 1) : 1;
        if (unitEl) unitEl.textContent = formatINR(price);
        if (qtyEl) qtyEl.textContent = `${pax} passenger${pax > 1 ? "s" : ""}${clsLabel ? " (" + clsLabel + ")" : ""}`;
        if (totalEl) totalEl.textContent = formatINR(price * pax);
      };
      if (classSelect) classSelect.addEventListener("change", update);
      if (paxSelect) paxSelect.addEventListener("change", update);
      update();
    } else if (category === "hotel") {
      const unitPrice = Number(calcBox.getAttribute("data-unit-price")) || 0;
      const ciInput = document.getElementById("booking-check-in");
      const coInput = document.getElementById("booking-check-out");
      const roomsSelect = document.getElementById("booking-rooms");
      const update = () => {
        let nights = 1;
        if (ciInput && coInput && ciInput.value && coInput.value) {
          const d1 = new Date(ciInput.value + "T00:00:00");
          const d2 = new Date(coInput.value + "T00:00:00");
          const diff = Math.round((d2 - d1) / (1000 * 60 * 60 * 24));
          if (!isNaN(diff) && diff > 0) nights = diff;
        }
        const rooms = roomsSelect ? Math.max(1, Number(roomsSelect.value) || 1) : 1;
        if (unitEl) unitEl.textContent = formatINR(unitPrice) + " / night";
        if (qtyEl) qtyEl.textContent = `${nights} night${nights > 1 ? "s" : ""} × ${rooms} room${rooms > 1 ? "s" : ""}`;
        if (totalEl) totalEl.textContent = formatINR(unitPrice * nights * rooms);
      };
      if (ciInput) ciInput.addEventListener("change", update);
      if (coInput) coInput.addEventListener("change", update);
      if (roomsSelect) roomsSelect.addEventListener("change", update);
      update();
    }
  }

  /* ------------------------------------------------------------------------
     7. Confirm Cancel Booking Prompt
     ------------------------------------------------------------------------ */
  function initCancelConfirmations() {
    document.querySelectorAll("form[data-confirm]").forEach((form) => {
      form.addEventListener("submit", (event) => {
        const message = form.getAttribute("data-confirm");
        if (message && !window.confirm(message)) {
          event.preventDefault();
        }
      });
    });
  }

  /* ------------------------------------------------------------------------
     8. Auto-dismiss gentle info/success flash alerts
     ------------------------------------------------------------------------ */
  function initAutoDismissAlerts() {
    document.querySelectorAll(".alert.auto-dismiss").forEach((alertEl) => {
      window.setTimeout(() => {
        if (window.bootstrap && window.bootstrap.Alert) {
          const instance = window.bootstrap.Alert.getOrCreateInstance(alertEl);
          instance.close();
        }
      }, 6500);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initHeroTabs();
    initSwapButtons();
    initDatePairings();
    initPasswordHelpers();
    initBusSeatMap();
    initBookingPriceCalculators();
    initCancelConfirmations();
    initAutoDismissAlerts();
  });
})();

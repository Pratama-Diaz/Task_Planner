(function () {
    "use strict";

    /* ======================= TOAST NOTIFICATIONS ======================= */

    function initToasts() {
        var toasts = document.querySelectorAll(".toast");
        toasts.forEach(function (toast) {
            var closeBtn = toast.querySelector(".toast-close");
            var timer = null;

            function dismiss() {
                if (toast.classList.contains("toast-leaving")) return;
                toast.classList.add("toast-leaving");
                setTimeout(function () {
                    toast.remove();
                }, 200);
            }

            function startTimer() {
                timer = setTimeout(dismiss, 4200);
            }

            function stopTimer() {
                if (timer) {
                    clearTimeout(timer);
                    timer = null;
                }
            }

            if (closeBtn) {
                closeBtn.addEventListener("click", dismiss);
            }

            toast.addEventListener("mouseenter", stopTimer);
            toast.addEventListener("mouseleave", startTimer);
            startTimer();
        });
    }

    /* ======================= AUTH INTERACTIONS ======================= */

    function initPasswordToggles() {
        var buttons = document.querySelectorAll("[data-toggle-password]");
        buttons.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var targetId = btn.getAttribute("data-toggle-password");
                var input = document.getElementById(targetId);
                if (!input) return;

                var eyeOpen = btn.querySelector(".eye-open");
                var eyeClosed = btn.querySelector(".eye-closed");
                var isHidden = input.type === "password";

                input.type = isHidden ? "text" : "password";
                btn.setAttribute("aria-label", isHidden ? "Sembunyikan password" : "Tampilkan password");

                if (eyeOpen && eyeClosed) {
                    eyeOpen.classList.toggle("hidden", isHidden);
                    eyeClosed.classList.toggle("hidden", !isHidden);
                }
            });
        });

        var registerHint = document.getElementById("password-hint");
        var passwordInput = document.getElementById("password");
        if (registerHint && passwordInput) {
            passwordInput.addEventListener("input", function () {
                registerHint.classList.toggle("is-valid", passwordInput.value.length >= 4);
            });
        }
    }

    /* ======================= DATE FORMATTING & URGENCY ======================= */

    var BULAN_ID = [
        "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
        "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
    ];

    var BULAN_PANJANG_ID = [
        "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember"
    ];

    var HARI_ID = [
        "Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"
    ];

    function parseLocalDate(yyyyMmDd) {
        if (!yyyyMmDd) return null;
        var parts = yyyyMmDd.split("-");
        if (parts.length !== 3) return null;
        return new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    }

    function toIsoDate(dateObj) {
        var y = dateObj.getFullYear();
        var m = String(dateObj.getMonth() + 1).padStart(2, "0");
        var d = String(dateObj.getDate()).padStart(2, "0");
        return y + "-" + m + "-" + d;
    }

    function initTodayHeader() {
        var el = document.getElementById("today-date");
        if (!el) return;
        var now = new Date();
        el.textContent = HARI_ID[now.getDay()] + ", " + now.getDate() + " " + BULAN_PANJANG_ID[now.getMonth()] + " " + now.getFullYear();
    }

    function initDeadlines() {
        var now = new Date();
        var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());

        var badges = document.querySelectorAll("[data-deadline-display]");
        badges.forEach(function (badge) {
            var raw = badge.getAttribute("data-deadline-display");
            var isDone = badge.getAttribute("data-done") === "true";
            var target = parseLocalDate(raw);
            var textEl = badge.querySelector(".deadline-text");
            if (!target || !textEl) return;

            var formatted = target.getDate() + " " + BULAN_ID[target.getMonth()] + " " + target.getFullYear();
            if (isDone) {
                textEl.textContent = formatted;
                return;
            }

            var diffDays = Math.round((target.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
            if (diffDays < 0) {
                badge.classList.add("is-overdue");
                textEl.textContent = formatted + " · Terlambat " + Math.abs(diffDays) + " hari";
            } else if (diffDays === 0) {
                badge.classList.add("is-soon");
                textEl.textContent = formatted + " · Hari ini";
            } else if (diffDays === 1) {
                badge.classList.add("is-soon");
                textEl.textContent = formatted + " · Besok";
            } else if (diffDays <= 3) {
                badge.classList.add("is-soon");
                textEl.textContent = formatted + " · " + diffDays + " hari lagi";
            } else {
                textEl.textContent = formatted;
            }
        });
    }

    /* ======================= MODALS ======================= */

    function openModal(modalId) {
        var modal = document.getElementById(modalId);
        if (!modal) return;
        modal.classList.add("is-open");
        modal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";

        var focusTarget = modal.querySelector("input:not([type='hidden']), textarea, button.btn-danger");
        if (focusTarget) {
            setTimeout(function () {
                focusTarget.focus();
            }, 60);
        }
    }

    function closeModal(modalId) {
        var modal = document.getElementById(modalId);
        if (!modal) return;
        modal.classList.remove("is-open");
        modal.setAttribute("aria-hidden", "true");

        var anyOpen = document.querySelector(".modal-backdrop.is-open");
        if (!anyOpen) {
            document.body.style.overflow = "";
        }
    }

    function closeAllModals() {
        document.querySelectorAll(".modal-backdrop.is-open").forEach(function (modal) {
            closeModal(modal.id);
        });
    }

    function initModals() {
        var openTaskBtns = document.querySelectorAll("#btn-open-task-modal, [data-open-task-modal]");
        openTaskBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                openModal("task-modal");
            });
        });

        document.querySelectorAll("[data-close-modal]").forEach(function (btn) {
            btn.addEventListener("click", function () {
                closeModal(btn.getAttribute("data-close-modal"));
            });
        });

        document.querySelectorAll(".modal-backdrop").forEach(function (backdrop) {
            backdrop.addEventListener("click", function (event) {
                if (event.target === backdrop) {
                    closeModal(backdrop.id);
                }
            });
        });

        // Delete confirmation modal wiring
        var pendingDeleteId = null;
        var deleteNameEl = document.getElementById("delete-task-name");
        var confirmDeleteBtn = document.getElementById("btn-confirm-delete");

        document.querySelectorAll("[data-delete-id]").forEach(function (btn) {
            btn.addEventListener("click", function () {
                pendingDeleteId = btn.getAttribute("data-delete-id");
                var title = btn.getAttribute("data-delete-title") || "";
                if (deleteNameEl) {
                    deleteNameEl.textContent = title;
                }
                openModal("delete-modal");
            });
        });

        if (confirmDeleteBtn) {
            confirmDeleteBtn.addEventListener("click", function () {
                if (!pendingDeleteId) return;
                var form = document.getElementById("delete-form-" + pendingDeleteId);
                if (form) {
                    form.submit();
                }
            });
        }
    }

    /* ======================= TASK FORM CONTROLS ======================= */

    function initTaskFormControls() {
        var hiddenType = document.getElementById("jenis_tugas");
        var fieldFile = document.getElementById("field-file-type");
        var fieldExam = document.getElementById("field-exam-type");
        var typeButtons = document.querySelectorAll("[data-task-type]");

        if (hiddenType && typeButtons.length > 0) {
            typeButtons.forEach(function (btn) {
                btn.addEventListener("click", function () {
                    var selected = btn.getAttribute("data-task-type");
                    hiddenType.value = selected;

                    typeButtons.forEach(function (b) {
                        var active = b === btn;
                        b.classList.toggle("is-active", active);
                        b.setAttribute("aria-pressed", active ? "true" : "false");
                    });

                    if (fieldFile && fieldExam) {
                        fieldFile.classList.toggle("hidden", selected !== "assignment");
                        fieldExam.classList.toggle("hidden", selected !== "exam");
                    }
                });
            });
        }

        // Choice chips (file_type & exam_type)
        document.querySelectorAll(".chip-group").forEach(function (group) {
            var targetId = group.getAttribute("data-chip-target");
            var hiddenInput = document.getElementById(targetId);
            if (!hiddenInput) return;

            var chips = group.querySelectorAll(".choice-chip");
            chips.forEach(function (chip) {
                chip.addEventListener("click", function () {
                    hiddenInput.value = chip.getAttribute("data-value");
                    chips.forEach(function (c) {
                        c.classList.toggle("is-active", c === chip);
                    });
                });
            });
        });

        // Quick date presets
        var deadlineInput = document.getElementById("deadline");
        if (deadlineInput) {
            var now = new Date();
            if (!deadlineInput.value) {
                var tomorrow = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
                deadlineInput.value = toIsoDate(tomorrow);
            }

            document.querySelectorAll("[data-date-offset]").forEach(function (btn) {
                btn.addEventListener("click", function () {
                    var offset = Number(btn.getAttribute("data-date-offset")) || 0;
                    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + offset);
                    deadlineInput.value = toIsoDate(d);
                    deadlineInput.focus();
                });
            });
        }
    }

    /* ======================= FILTER, SEARCH & SORT ======================= */

    function initTaskFiltering() {
        var list = document.getElementById("task-list");
        if (!list) return;

        var items = Array.prototype.slice.call(list.querySelectorAll(".task-item"));
        var filterTabs = document.querySelectorAll(".filter-tab");
        var searchInput = document.getElementById("task-search");
        var sortSelect = document.getElementById("task-sort");
        var emptyFilterState = document.getElementById("filter-empty-state");
        var resetBtn = document.getElementById("btn-reset-filters");

        var currentFilter = "all";
        var currentQuery = "";
        var currentSort = "newest";

        // Populate Assignment & Exam counts accurately
        var assignmentCount = items.filter(function (el) {
            return el.getAttribute("data-type") === "assignment";
        }).length;
        var examCount = items.filter(function (el) {
            return el.getAttribute("data-type") === "exam";
        }).length;

        var assignBadge = document.querySelector('[data-count-for="assignment"]');
        var examBadge = document.querySelector('[data-count-for="exam"]');
        if (assignBadge) assignBadge.textContent = String(assignmentCount);
        if (examBadge) examBadge.textContent = String(examCount);

        function applyState() {
            var sorted = items.slice().sort(function (a, b) {
                if (currentSort === "deadline-asc") {
                    return a.getAttribute("data-deadline").localeCompare(b.getAttribute("data-deadline"));
                }
                if (currentSort === "deadline-desc") {
                    return b.getAttribute("data-deadline").localeCompare(a.getAttribute("data-deadline"));
                }
                if (currentSort === "title-asc") {
                    return a.getAttribute("data-title").localeCompare(b.getAttribute("data-title"));
                }
                return Number(b.getAttribute("data-id")) - Number(a.getAttribute("data-id"));
            });

            var visibleCount = 0;
            sorted.forEach(function (item) {
                list.appendChild(item);

                var status = item.getAttribute("data-status");
                var type = item.getAttribute("data-type");
                var title = item.getAttribute("data-title") || "";
                var desc = item.getAttribute("data-desc") || "";

                var matchesFilter = true;
                if (currentFilter === "pending") matchesFilter = status === "pending";
                else if (currentFilter === "done") matchesFilter = status === "done";
                else if (currentFilter === "assignment") matchesFilter = type === "assignment";
                else if (currentFilter === "exam") matchesFilter = type === "exam";

                var matchesSearch = !currentQuery ||
                    title.indexOf(currentQuery) !== -1 ||
                    desc.indexOf(currentQuery) !== -1;

                var visible = matchesFilter && matchesSearch;
                item.classList.toggle("hidden", !visible);
                if (visible) visibleCount += 1;
            });

            if (emptyFilterState) {
                emptyFilterState.classList.toggle("hidden", visibleCount > 0);
            }
            list.classList.toggle("hidden", visibleCount === 0);
        }

        filterTabs.forEach(function (tab) {
            tab.addEventListener("click", function () {
                currentFilter = tab.getAttribute("data-filter") || "all";
                filterTabs.forEach(function (t) {
                    var active = t === tab;
                    t.classList.toggle("is-active", active);
                    t.setAttribute("aria-selected", active ? "true" : "false");
                });
                applyState();
            });
        });

        if (searchInput) {
            searchInput.addEventListener("input", function () {
                currentQuery = searchInput.value.trim().toLowerCase();
                applyState();
            });
        }

        if (sortSelect) {
            sortSelect.addEventListener("change", function () {
                currentSort = sortSelect.value;
                applyState();
            });
        }

        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                currentFilter = "all";
                currentQuery = "";
                if (searchInput) searchInput.value = "";
                filterTabs.forEach(function (t) {
                    var isAll = t.getAttribute("data-filter") === "all";
                    t.classList.toggle("is-active", isAll);
                    t.setAttribute("aria-selected", isAll ? "true" : "false");
                });
                applyState();
            });
        }
    }

    /* ======================= KEYBOARD SHORTCUTS ======================= */

    function initKeyboardShortcuts() {
        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                closeAllModals();
                return;
            }

            var tag = (event.target && event.target.tagName) ? event.target.tagName.toLowerCase() : "";
            var isTyping = tag === "input" || tag === "textarea" || tag === "select" || event.target.isContentEditable;
            if (isTyping || event.ctrlKey || event.metaKey || event.altKey) return;

            if (event.key === "n" || event.key === "N") {
                var taskModal = document.getElementById("task-modal");
                if (taskModal) {
                    event.preventDefault();
                    openModal("task-modal");
                }
            } else if (event.key === "/") {
                var searchInput = document.getElementById("task-search");
                if (searchInput) {
                    event.preventDefault();
                    searchInput.focus();
                }
            }
        });
    }

    /* ======================= BOOTSTRAP ======================= */

    document.addEventListener("DOMContentLoaded", function () {
        initToasts();
        initPasswordToggles();
        initTodayHeader();
        initDeadlines();
        initModals();
        initTaskFormControls();
        initTaskFiltering();
        initKeyboardShortcuts();
    });
})();

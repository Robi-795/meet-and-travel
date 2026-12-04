(function () {
    const toastRoot = document.getElementById("toast-root");

    function getCookie(name) {
        const cookies = document.cookie ? document.cookie.split(";") : [];
        for (const cookie of cookies) {
            const trimmed = cookie.trim();
            if (trimmed.startsWith(`${name}=`)) {
                return decodeURIComponent(trimmed.slice(name.length + 1));
            }
        }
        return "";
    }

    function showToast(message, type = "success") {
        if (!toastRoot || !message) return;
        const toast = document.createElement("div");
        toast.className = `toast ${type}`;
        toast.textContent = message;
        toastRoot.appendChild(toast);
        window.setTimeout(() => {
            toast.style.opacity = "0";
            toast.style.transform = "translateY(8px)";
            window.setTimeout(() => toast.remove(), 220);
        }, 3600);
    }

    function escapeHtml(value) {
        return String(value || "")
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;")
            .replaceAll('"', "&quot;")
            .replaceAll("'", "&#039;");
    }

    async function fetchJson(url, options = {}) {
        const response = await fetch(url, {
            ...options,
            headers: {
                "X-CSRFToken": getCookie("csrftoken"),
                "X-Requested-With": "XMLHttpRequest",
                ...(options.headers || {}),
            },
        });
        const data = await response.json();
        if (!response.ok) {
            const error = new Error(data.message || "Request failed.");
            error.data = data;
            throw error;
        }
        return data;
    }

    function clearErrors(form) {
        form.querySelectorAll(".field-error.js-error").forEach((error) => error.remove());
        form.querySelectorAll(".is-invalid").forEach((field) => field.classList.remove("is-invalid"));
    }

    function showFieldError(field, message) {
        if (!field || !message) return;
        field.classList.add("is-invalid");
        const error = document.createElement("span");
        error.className = "field-error js-error";
        error.textContent = message;
        const group = field.closest(".field-group") || field.parentElement;
        group.appendChild(error);
    }

    function validateRequiredFields(form) {
        let valid = true;
        form.querySelectorAll("[required]").forEach((field) => {
            if (!field.value.trim()) {
                showFieldError(field, "This field is required.");
                valid = false;
            }
        });
        return valid;
    }

    function validatePlanDates(form) {
        const start = form.querySelector('[name="start_date"]');
        const end = form.querySelector('[name="end_date"]');
        if (!start || !end || !start.value || !end.value) return true;
        if (new Date(end.value) < new Date(start.value)) {
            showFieldError(end, "End date must be on or after the start date.");
            return false;
        }
        return true;
    }

    function validatePlanForm(form) {
        clearErrors(form);
        const hasRequiredFields = validateRequiredFields(form);
        const hasValidDates = validatePlanDates(form);
        return hasRequiredFields && hasValidDates;
    }

    function renderServerErrors(form, errors) {
        clearErrors(form);
        Object.entries(errors || {}).forEach(([name, fieldErrors]) => {
            const field = form.querySelector(`[name="${name}"]`);
            const message = fieldErrors.map((error) => error.message).join(" ");
            showFieldError(field, message);
        });
    }

    function renderPlanCard(plan) {
        return `
            <article class="plan-card" id="plan-${plan.id}" data-plan-card="${plan.id}">
                <div class="plan-card-top">
                    <span class="plan-type">${escapeHtml(plan.trip_type_display)}</span>
                    <span class="plan-budget">$${escapeHtml(plan.budget)}</span>
                </div>
                <h3>${escapeHtml(plan.destination)}</h3>
                <p class="plan-dates">${escapeHtml(plan.start_date_display)} - ${escapeHtml(plan.end_date_display)}</p>
                <p class="plan-description">${escapeHtml(plan.description || "No description yet.")}</p>
                <div class="card-actions">
                    <a class="btn btn-light btn-small" href="${escapeHtml(plan.edit_url)}">Edit</a>
                    <button
                        class="btn btn-danger btn-small"
                        type="button"
                        data-delete-plan
                        data-delete-url="${escapeHtml(plan.delete_url)}"
                    >
                        Delete
                    </button>
                </div>
            </article>
        `;
    }

    function upsertPlanCard(plan) {
        const list = document.querySelector("[data-plan-list]");
        if (!list) return;
        const existing = document.querySelector(`[data-plan-card="${plan.id}"]`);
        if (existing) {
            existing.outerHTML = renderPlanCard(plan);
        } else {
            list.insertAdjacentHTML("afterbegin", renderPlanCard(plan));
        }
        document.querySelectorAll("[data-empty-state]").forEach((state) => state.classList.add("is-hidden"));
    }

    function updateStats(stats) {
        if (!stats) return;
        document.querySelectorAll("[data-stat-total]").forEach((node) => {
            node.textContent = stats.total;
        });
        document.querySelectorAll("[data-stat-upcoming]").forEach((node) => {
            node.textContent = stats.upcoming;
        });
    }

    function updateEmptyState() {
        const hasCards = Boolean(document.querySelector("[data-plan-card]"));
        document.querySelectorAll("[data-empty-state]").forEach((state) => {
            state.classList.toggle("is-hidden", hasCards);
        });
    }

    function closeModal(modal) {
        if (!modal) return;
        modal.classList.remove("is-open");
        modal.setAttribute("aria-hidden", "true");
    }

    function initModal() {
        document.querySelectorAll("[data-modal-open]").forEach((button) => {
            button.addEventListener("click", () => {
                const modal = document.getElementById(button.dataset.modalOpen);
                if (!modal) return;
                modal.classList.add("is-open");
                modal.setAttribute("aria-hidden", "false");
                const firstField = modal.querySelector("input, select, textarea, button");
                if (firstField) firstField.focus();
            });
        });

        document.querySelectorAll("[data-modal-close]").forEach((button) => {
            button.addEventListener("click", () => closeModal(button.closest("[data-plan-modal]")));
        });

        document.querySelectorAll("[data-plan-modal]").forEach((modal) => {
            modal.addEventListener("click", (event) => {
                if (event.target === modal) closeModal(modal);
            });
        });

        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape") {
                document.querySelectorAll("[data-plan-modal].is-open").forEach(closeModal);
            }
        });
    }

    function initImagePreview() {
        const input = document.querySelector("[data-image-input]");
        const preview = document.querySelector("[data-image-preview]");
        if (!input || !preview) return;

        input.addEventListener("change", () => {
            const file = input.files && input.files[0];
            if (!file) return;
            if (!file.type.startsWith("image/")) {
                showToast("Please choose an image file.", "error");
                input.value = "";
                return;
            }
            const reader = new FileReader();
            reader.onload = (event) => {
                preview.src = event.target.result;
            };
            reader.readAsDataURL(file);
        });
    }

    function initPlanForms() {
        document.querySelectorAll("[data-plan-form]").forEach((form) => {
            form.addEventListener("submit", async (event) => {
                if (!validatePlanForm(form)) {
                    event.preventDefault();
                    showToast("Please fix the highlighted fields.", "error");
                    return;
                }

                if (form.dataset.ajax !== "true") return;
                event.preventDefault();

                const submitButton = form.querySelector('[type="submit"]');
                if (submitButton) submitButton.disabled = true;

                try {
                    const response = await fetch(form.action, {
                        method: "POST",
                        body: new FormData(form),
                        headers: {
                            "X-CSRFToken": getCookie("csrftoken"),
                            "X-Requested-With": "XMLHttpRequest",
                        },
                    });
                    const data = await response.json();
                    if (!response.ok || !data.success) {
                        renderServerErrors(form, data.errors);
                        showToast(data.message || "Please review the form.", "error");
                        return;
                    }

                    upsertPlanCard(data.plan);
                    updateStats(data.stats);
                    showToast(data.message, "success");
                    form.reset();
                    clearErrors(form);
                    closeModal(form.closest("[data-plan-modal]"));
                } catch (error) {
                    showToast("Something went wrong. Please try again.", "error");
                } finally {
                    if (submitButton) submitButton.disabled = false;
                }
            });
        });
    }

    function initAuthValidation() {
        document.querySelectorAll('[data-validate="auth"]').forEach((form) => {
            form.querySelectorAll("input, textarea, select").forEach((field) => {
                field.classList.add("form-control");
                field.setAttribute("required", "required");
            });
            form.addEventListener("submit", (event) => {
                clearErrors(form);
                if (!validateRequiredFields(form)) {
                    event.preventDefault();
                    showToast("Please complete all required fields.", "error");
                }
            });
        });
    }

    function initAjaxDelete() {
        document.addEventListener("click", async (event) => {
            const button = event.target.closest("[data-delete-plan]");
            if (!button) return;
            if (!window.confirm("Delete this travel plan?")) return;

            button.disabled = true;
            try {
                const response = await fetch(button.dataset.deleteUrl, {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": getCookie("csrftoken"),
                        "X-Requested-With": "XMLHttpRequest",
                    },
                });
                const data = await response.json();
                if (!response.ok || !data.success) {
                    showToast(data.message || "Could not delete this plan.", "error");
                    return;
                }
                const card = button.closest("[data-plan-card]");
                if (card) card.remove();
                updateStats(data.stats);
                updateEmptyState();
                showToast(data.message, "success");
            } catch (error) {
                showToast("Something went wrong. Please try again.", "error");
            } finally {
                button.disabled = false;
            }
        });
    }

    function initLiveFilters() {
        document.querySelectorAll("[data-live-filter]").forEach((filterRoot) => {
            const panel = filterRoot.closest(".content-panel") || document;
            const cards = Array.from(panel.querySelectorAll("[data-filter-card]"));
            const destinationInput = filterRoot.querySelector("[data-filter-destination]");
            const budgetInput = filterRoot.querySelector("[data-filter-budget]");
            const dateInput = filterRoot.querySelector("[data-filter-date]");
            const filterEmpty = panel.querySelector("[data-filter-empty]");

            function applyFilters() {
                const destination = (destinationInput?.value || "").trim().toLowerCase();
                const budget = Number.parseFloat(budgetInput?.value || "");
                const date = dateInput?.value || "";
                let visibleCount = 0;

                cards.forEach((card) => {
                    const cardDestination = card.dataset.destination || "";
                    const cardBudget = Number.parseFloat(card.dataset.budget || "0");
                    const startDate = card.dataset.startDate || "";
                    const endDate = card.dataset.endDate || "";
                    const destinationMatches = !destination || cardDestination.includes(destination);
                    const budgetMatches = Number.isNaN(budget) || cardBudget <= budget;
                    const dateMatches = !date || (startDate <= date && date <= endDate);
                    const isVisible = destinationMatches && budgetMatches && dateMatches;

                    card.classList.toggle("is-hidden", !isVisible);
                    if (isVisible) visibleCount += 1;
                });

                if (filterEmpty) {
                    filterEmpty.classList.toggle("is-hidden", visibleCount > 0 || cards.length === 0);
                }
            }

            filterRoot.addEventListener("input", applyFilters);
            applyFilters();
        });
    }

    function reviewFormMarkup(requestId) {
        return `
            <form class="review-form" method="post" action="/matching/reviews/${requestId}/" data-review-form>
                <select class="form-control" name="rating" aria-label="Rating" required>
                    <option value="">Rate</option>
                    <option value="5">5 stars</option>
                    <option value="4">4 stars</option>
                    <option value="3">3 stars</option>
                    <option value="2">2 stars</option>
                    <option value="1">1 star</option>
                </select>
                <input class="form-control" name="comment" type="text" placeholder="Optional review">
                <button class="btn btn-light btn-small" type="submit">Save review</button>
            </form>
        `;
    }

    function updateMatchRequestButton(card, match) {
        const button = card?.querySelector("[data-send-request]");
        if (!button || !match) return;

        if (match.request_status === "accepted" && match.chat_url) {
            button.outerHTML = `<a class="btn btn-primary btn-small" href="${escapeHtml(match.chat_url)}">Open chat</a>`;
            return;
        }

        button.className = "btn btn-light btn-small";
        button.disabled = true;
        button.textContent = match.request_status ? match.request_status[0].toUpperCase() + match.request_status.slice(1) : "Sent";
    }

    function initJoinRequests() {
        document.addEventListener("click", async (event) => {
            const sendButton = event.target.closest("[data-send-request]");
            if (sendButton) {
                sendButton.disabled = true;
                try {
                    const data = await fetchJson(sendButton.dataset.sendUrl, { method: "POST" });
                    updateMatchRequestButton(sendButton.closest("[data-match-card]"), data.match);
                    showToast(data.message, "success");
                } catch (error) {
                    sendButton.disabled = false;
                    showToast(error.data?.message || "Could not send request.", "error");
                }
                return;
            }

            const responseButton = event.target.closest("[data-respond-request]");
            if (!responseButton) return;

            responseButton.disabled = true;
            const formData = new FormData();
            formData.append("action", responseButton.dataset.action);

            try {
                const data = await fetchJson(responseButton.dataset.url, {
                    method: "POST",
                    body: formData,
                });
                const card = responseButton.closest("[data-request-card]");
                const status = card?.querySelector("[data-request-status]");
                const actions = card?.querySelector("[data-request-actions]");

                if (status) {
                    status.textContent = data.request.status_display;
                    status.classList.remove("pending", "accepted", "rejected");
                    status.classList.add(data.request.status);
                }
                if (actions) {
                    if (data.request.status === "accepted") {
                        actions.innerHTML = `
                            <a class="btn btn-primary btn-small" href="${escapeHtml(data.request.chat_url)}">Chat</a>
                            ${data.request.can_review ? reviewFormMarkup(data.request.id) : ""}
                        `;
                    } else {
                        actions.innerHTML = "";
                    }
                }
                updateNotificationBadge(data.notifications);
                showToast(data.message, "success");
            } catch (error) {
                responseButton.disabled = false;
                showToast(error.data?.message || "Could not update request.", "error");
            }
        });
    }

    function initReviews() {
        document.addEventListener("submit", async (event) => {
            const form = event.target.closest("[data-review-form]");
            if (!form) return;
            event.preventDefault();

            const submitButton = form.querySelector('[type="submit"]');
            if (submitButton) submitButton.disabled = true;
            try {
                const data = await fetchJson(form.action, {
                    method: "POST",
                    body: new FormData(form),
                });
                showToast(`${data.message} New average: ${data.average}/5.`, "success");
                form.reset();
            } catch (error) {
                showToast(error.data?.message || "Could not save review.", "error");
            } finally {
                if (submitButton) submitButton.disabled = false;
            }
        });
    }

    function updateNotificationBadge(data) {
        if (!data) return;
        document.querySelectorAll("[data-notification-badge]").forEach((badge) => {
            badge.textContent = data.count;
            badge.classList.toggle("is-hidden", Number(data.count) === 0);
        });
    }

    function renderNotifications(list, items) {
        if (!list) return;
        if (!items || items.length === 0) {
            list.innerHTML = '<p class="muted-copy">No new alerts.</p>';
            return;
        }
        list.innerHTML = items
            .map(
                (item) => `
                    <a class="notification-item" href="${escapeHtml(item.url)}">
                        <span>${escapeHtml(item.text)}</span>
                    </a>
                `
            )
            .join("");
    }

    function initNotifications() {
        const widget = document.querySelector("[data-notification-widget]");
        if (!widget) return;

        const dropdown = widget.querySelector("[data-notification-dropdown]");
        const list = widget.querySelector("[data-notification-list]");
        const toggle = widget.querySelector("[data-notification-toggle]");
        const markRead = widget.querySelector("[data-notification-read]");

        async function refreshNotifications() {
            try {
                const data = await fetchJson(widget.dataset.notificationUrl);
                updateNotificationBadge(data);
                renderNotifications(list, data.items);
            } catch (error) {
                // Notification polling should stay quiet if the user is logged out in another tab.
            }
        }

        toggle?.addEventListener("click", async () => {
            dropdown?.classList.toggle("is-open");
            await refreshNotifications();
        });

        markRead?.addEventListener("click", async () => {
            try {
                const data = await fetchJson(widget.dataset.markReadUrl, { method: "POST" });
                updateNotificationBadge(data.notifications);
                renderNotifications(list, data.notifications.items);
            } catch (error) {
                showToast("Could not mark alerts as read.", "error");
            }
        });

        document.addEventListener("click", (event) => {
            if (!widget.contains(event.target)) {
                dropdown?.classList.remove("is-open");
            }
        });

        refreshNotifications();
        window.setInterval(refreshNotifications, 15000);
    }

    function renderMessage(message) {
        return `
            <article class="message-bubble ${message.is_mine ? "mine" : ""}" data-message-id="${message.id}">
                <span>${escapeHtml(message.sender)}</span>
                <p>${escapeHtml(message.body)}</p>
                <small>${escapeHtml(message.created_at)}</small>
            </article>
        `;
    }

    function initChat() {
        const chat = document.querySelector("[data-chat]");
        if (!chat) return;

        const list = chat.querySelector("[data-message-list]");
        const form = chat.querySelector("[data-chat-form]");
        const input = form?.querySelector('[name="body"]');

        function lastMessageId() {
            const messages = list.querySelectorAll("[data-message-id]");
            const last = messages[messages.length - 1];
            return last ? Number.parseInt(last.dataset.messageId, 10) : 0;
        }

        function appendMessages(messages) {
            if (!messages || messages.length === 0) return;
            list.querySelector("[data-chat-empty]")?.remove();
            const existingIds = new Set(
                Array.from(list.querySelectorAll("[data-message-id]")).map((node) => node.dataset.messageId)
            );
            messages.forEach((message) => {
                if (!existingIds.has(String(message.id))) {
                    list.insertAdjacentHTML("beforeend", renderMessage(message));
                }
            });
            list.scrollTop = list.scrollHeight;
        }

        async function refreshMessages() {
            const separator = chat.dataset.feedUrl.includes("?") ? "&" : "?";
            const url = `${chat.dataset.feedUrl}${separator}after=${lastMessageId()}`;
            try {
                const data = await fetchJson(url);
                appendMessages(data.messages);
            } catch (error) {
                // Keep chat polling silent so a transient request does not interrupt typing.
            }
        }

        form?.addEventListener("submit", async (event) => {
            event.preventDefault();
            if (!input.value.trim()) {
                showToast("Message cannot be empty.", "error");
                return;
            }

            const submitButton = form.querySelector('[type="submit"]');
            if (submitButton) submitButton.disabled = true;
            try {
                const data = await fetchJson(chat.dataset.sendUrl, {
                    method: "POST",
                    body: new FormData(form),
                });
                appendMessages([data.message]);
                form.reset();
                input.focus();
            } catch (error) {
                showToast(error.data?.message || "Could not send message.", "error");
            } finally {
                if (submitButton) submitButton.disabled = false;
            }
        });

        list.scrollTop = list.scrollHeight;
        window.setInterval(refreshMessages, 4000);
    }

    function initDjangoMessages() {
        const messageRoot = document.getElementById("django-messages");
        if (!messageRoot) return;
        messageRoot.querySelectorAll("[data-level]").forEach((node) => {
            const level = node.dataset.level.includes("error") ? "error" : node.dataset.level;
            showToast(node.textContent, level);
        });
    }

    document.addEventListener("DOMContentLoaded", () => {
        initDjangoMessages();
        initModal();
        initImagePreview();
        initPlanForms();
        initAuthValidation();
        initAjaxDelete();
        initLiveFilters();
        initJoinRequests();
        initReviews();
        initNotifications();
        initChat();
    });

    window.showToast = showToast;
})();

const titleInput = document.getElementById("titleInput");
const moduleInput = document.getElementById("moduleInput");
const descriptionInput = document.getElementById("descriptionInput");
const logInput = document.getElementById("logInput");

const analyzeButton = document.getElementById("analyzeButton");
const statusBox = document.getElementById("statusBox");
const loadingBox = document.getElementById("loadingBox");

const categoryValue = document.getElementById("categoryValue");
const priorityValue = document.getElementById("priorityValue");
const teamValue = document.getElementById("teamValue");
const confidenceValue = document.getElementById("confidenceValue");

const impactValue = document.getElementById("impactValue");
const causeValue = document.getElementById("causeValue");
const missingInfoList = document.getElementById("missingInfoList");
const actionsList = document.getElementById("actionsList");
const internalSummaryValue = document.getElementById("internalSummaryValue");
const customerReplyValue = document.getElementById("customerReplyValue");

const ticketsList = document.getElementById("ticketsList");

function setLoading(isLoading) {
    loadingBox.classList.toggle("hidden", !isLoading);
    analyzeButton.disabled = isLoading;
}

function setText(element, text) {
    element.classList.remove("empty");
    element.textContent = text || "-";
}

function setList(element, items) {
    element.classList.remove("empty");
    element.innerHTML = "";

    if (!items || items.length === 0) {
        const li = document.createElement("li");
        li.textContent = "Nu au fost identificate.";
        element.appendChild(li);
        return;
    }

    items.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = item;
        element.appendChild(li);
    });
}

function clearResults() {
    categoryValue.textContent = "-";
    priorityValue.textContent = "-";
    teamValue.textContent = "-";
    confidenceValue.textContent = "-";

    impactValue.textContent = "Rezultatul va apărea aici.";
    causeValue.textContent = "Rezultatul va apărea aici.";
    internalSummaryValue.textContent = "Rezultatul va apărea aici.";
    customerReplyValue.textContent = "Rezultatul va apărea aici.";

    missingInfoList.innerHTML = "<li>Rezultatul va apărea aici.</li>";
    actionsList.innerHTML = "<li>Rezultatul va apărea aici.</li>";
}

function renderAnalysis(analysis) {
    categoryValue.textContent = analysis.category || "-";
    priorityValue.textContent = analysis.priority || "-";
    teamValue.textContent = analysis.team || "-";

    const confidence = analysis.confidence;
    confidenceValue.textContent =
        typeof confidence === "number" ? `${Math.round(confidence * 100)}%` : "-";

    setText(impactValue, analysis.customer_impact);
    setText(causeValue, analysis.likely_cause);
    setText(internalSummaryValue, analysis.internal_summary);
    setText(customerReplyValue, analysis.customer_reply);

    setList(missingInfoList, analysis.missing_information);
    setList(actionsList, analysis.recommended_actions);
}

async function updateTicketStatus(ticketId, status) {
    try {
        const response = await fetch(`/tickets/${ticketId}/status`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ status }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Eroare la actualizarea statusului.");
        }

        statusBox.textContent = `Statusul ticketului #${ticketId} a fost actualizat la ${status}.`;
        await loadTickets();
    } catch (error) {
        statusBox.textContent = error.message;
    }
}

async function loadTicketDetails(ticketId) {
    try {
        const response = await fetch(`/tickets/${ticketId}`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Eroare la încărcarea ticketului.");
        }

        const ticket = data.ticket;

        const analysis = {
            category: ticket.category,
            priority: ticket.priority,
            team: ticket.team,
            confidence: ticket.confidence,
            customer_impact: ticket.customer_impact,
            likely_cause: ticket.likely_cause,
            missing_information: ticket.missing_information,
            recommended_actions: ticket.recommended_actions,
            internal_summary: ticket.internal_summary,
            customer_reply: ticket.customer_reply,
        };

        renderAnalysis(analysis);

        titleInput.value = ticket.title || "";
        moduleInput.value = ticket.affected_module || "";
        descriptionInput.value = ticket.description || "";
        logInput.value = ticket.error_log || "";

        statusBox.textContent = `Ticketul #${ticketId} a fost încărcat din istoric.`;
    } catch (error) {
        statusBox.textContent = error.message;
    }
}

async function loadTickets() {
    try {
        const response = await fetch("/tickets");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Eroare la încărcarea istoricului.");
        }

        ticketsList.classList.remove("empty");

        if (!data.tickets || data.tickets.length === 0) {
            ticketsList.classList.add("empty");
            ticketsList.textContent = "Nu există tichete analizate încă.";
            return;
        }

        ticketsList.innerHTML = "";

        data.tickets.forEach((ticket) => {
            const item = document.createElement("div");
            item.className = "ticket-item";

            item.addEventListener("click", async () => {
                await loadTicketDetails(ticket.id);
            });

            const title = document.createElement("div");
            title.className = "ticket-title";
            title.textContent = `#${ticket.id} ${ticket.title}`;

            const meta = document.createElement("div");
            meta.className = "ticket-meta";
            meta.textContent =
                `Priority: ${ticket.priority || "-"} | ` +
                `Team: ${ticket.team || "-"} | ` +
                `Category: ${ticket.category || "-"}`;

            const statusRow = document.createElement("div");
            statusRow.className = "ticket-status-row";

            const statusLabel = document.createElement("span");
            statusLabel.className = "ticket-status-label";
            statusLabel.textContent = "Status: ";

            const statusSelect = document.createElement("select");
            statusSelect.className = "ticket-status-select";

            const statuses = ["new", "in_review", "escalated", "resolved"];

            statuses.forEach((status) => {
                const option = document.createElement("option");
                option.value = status;
                option.textContent = status;

                if (status === ticket.status) {
                    option.selected = true;
                }

                statusSelect.appendChild(option);
        });

        statusSelect.addEventListener("change", async (event) => {
            event.stopPropagation();
            await updateTicketStatus(ticket.id, statusSelect.value);
        });

        statusSelect.addEventListener("click", (event) => {
            event.stopPropagation();
        });

        statusRow.appendChild(statusLabel);
        statusRow.appendChild(statusSelect);

            const date = document.createElement("div");
            date.className = "ticket-date";
            date.textContent = ticket.created_at || "";

            item.appendChild(title);
            item.appendChild(meta);
            item.appendChild(statusRow);
            item.appendChild(date);

            ticketsList.appendChild(item);
        });
    } catch (error) {
        ticketsList.textContent = error.message;
    }
}

async function analyzeTicket() {
    const title = titleInput.value.trim();
    const description = descriptionInput.value.trim();
    const affected_module = moduleInput.value.trim();
    const error_log = logInput.value.trim();

    if (!title || !description) {
        statusBox.textContent = "Titlul și descrierea sunt obligatorii.";
        return;
    }

    clearResults();
    setLoading(true);
    statusBox.textContent = "Se trimite ticketul către AI...";

    try {
        const response = await fetch("/tickets/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                title,
                description,
                affected_module,
                error_log,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Eroare la analiza ticketului.");
        }

        renderAnalysis(data.analysis);
        statusBox.textContent = "Analiza a fost generată cu succes.";

        await loadTickets();
    } catch (error) {
        statusBox.textContent = error.message;
    } finally {
        setLoading(false);
    }
}

analyzeButton.addEventListener("click", analyzeTicket);

loadTickets();


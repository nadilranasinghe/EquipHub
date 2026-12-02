document.addEventListener("DOMContentLoaded", () => {

    const loanList =
        document.getElementById("loan-list");

    const statusFilter =
        document.getElementById("status-filter");

    const loadingState =
        document.getElementById("loading-state");

    const emptyState =
        document.getElementById("empty-state");

    const errorState =
        document.getElementById("error-state");

    const successState =
        document.getElementById("success-state");

    const csrfToken = document.querySelector(
        "#csrf-form [name=csrfmiddlewaretoken]"
    ).value;

    let loans = [];
    let returning = false;

    // Format dates for display.
    function formatDate(value) {

        if (!value) {
            return "Not returned";
        }

        return new Date(value).toLocaleDateString(
            "en-CA",
            {
                year: "numeric",
                month: "short",
                day: "numeric"
            }
        );
    }

    // Display an error notification.
    function showError(message) {

        errorState.textContent = message;
        errorState.classList.remove("d-none");
    }

    // Display a success notification.
    function showSuccess(message) {

        successState.textContent = message;
        successState.classList.remove("d-none");
    }

    // Update the loan summary counters.
    function updateSummary() {

        const active = loans.filter(
            loan => loan.status === "active"
        ).length;

        const returned = loans.filter(
            loan => loan.status === "returned"
        ).length;

        const overdue = loans.filter(
            loan => loan.is_overdue
        ).length;

        document.getElementById(
            "active-count"
        ).textContent = active;

        document.getElementById(
            "returned-count"
        ).textContent = returned;

        document.getElementById(
            "overdue-count"
        ).textContent = overdue;
    }

    // Create a labelled loan information field.
    function createField(label, value) {

        const paragraph = document.createElement("p");
        paragraph.className = "mb-2";

        const heading = document.createElement("strong");
        heading.textContent = `${label}: `;

        const content = document.createElement("span");
        content.textContent = value;

        paragraph.append(heading, content);

        return paragraph;
    }

    // Create a reusable loan card.
    function createLoanCard(loan) {

        const column = document.createElement("div");
        column.className = "col-md-6";

        const card = document.createElement("article");
        card.className = "card loan-card h-100";

        const body = document.createElement("div");
        body.className = "card-body d-flex flex-column";

        const title = document.createElement("h2");
        title.className = "h5 fw-bold";
        title.textContent = loan.equipment_name;

        const badge = document.createElement("span");

        badge.className =
            "badge align-self-start mb-3";

        if (loan.status === "returned") {

            badge.classList.add("bg-success");
            badge.textContent = "Returned";

        } else if (loan.is_overdue) {

            badge.classList.add("bg-danger");
            badge.textContent = "Overdue";

        } else {

            badge.classList.add("bg-primary");
            badge.textContent = "Active";
        }

        body.append(
            title,
            badge,
            createField("Loan ID", loan.id),
            createField(
                "Borrowed",
                formatDate(loan.borrow_date)
            ),
            createField(
                "Due Date",
                formatDate(loan.due_date)
            ),
            createField(
                "Returned",
                formatDate(loan.return_date)
            )
        );

        const button = document.createElement("button");

        button.type = "button";

        if (loan.status === "active") {

            button.className =
                "btn btn-outline-primary mt-3";

            button.textContent = "Return Equipment";
            button.disabled = returning;

            button.addEventListener("click", () => {

                returnLoan(loan);
            });

        } else {

            button.className =
                "btn btn-outline-success mt-3";

            button.textContent = "Already Returned";
            button.disabled = true;
        }

        body.appendChild(button);
        card.appendChild(body);
        column.appendChild(card);

        return column;
    }

    // Display loans based on the selected filter.
    function renderLoans() {

        loanList.replaceChildren();
        emptyState.classList.add("d-none");

        const selectedStatus = statusFilter.value;

        let filteredLoans = loans;

        if (selectedStatus === "overdue") {

            filteredLoans = loans.filter(
                loan => loan.is_overdue
            );

        } else if (selectedStatus) {

            filteredLoans = loans.filter(
                loan => loan.status === selectedStatus
            );
        }

        if (filteredLoans.length === 0) {

            emptyState.classList.remove("d-none");
            return;
        }

        filteredLoans.forEach(loan => {

            loanList.appendChild(
                createLoanCard(loan)
            );
        });
    }

    // Retrieve all pages of personal loan records.
    async function loadLoans() {

        loadingState.classList.remove("d-none");

        loanList.replaceChildren();
        emptyState.classList.add("d-none");

        let url = "/api/loans/?mine=true";
        const results = [];

        try {

            while (url) {

                const response = await fetch(url, {

                    credentials: "same-origin",

                    headers: {
                        "Accept": "application/json"
                    }
                });

                if (
                    response.status === 403 ||
                    response.status === 401
                ) {

                    throw new Error(
                        "Please sign in again."
                    );
                }

                if (!response.ok) {

                    throw new Error(
                        "Unable to retrieve loan records."
                    );
                }

                const data = await response.json();

                results.push(...data.results);

                url = data.next;
            }

            loans = results;

            updateSummary();
            renderLoans();

        } catch (error) {

            loans = [];

            ["active-count", "returned-count",
             "overdue-count"].forEach(id => {

                document.getElementById(id)
                    .textContent = "-";
            });

            showError(error.message);

        } finally {

            loadingState.classList.add("d-none");
        }
    }

    // Return an active loan through the REST API.
    async function returnLoan(loan) {

        if (returning) {
            return;
        }

        const confirmed = window.confirm(
            `Return ${loan.equipment_name}?`
        );

        if (!confirmed) {
            return;
        }

        returning = true;

        errorState.classList.add("d-none");
        successState.classList.add("d-none");

        renderLoans();

        try {

            const response = await fetch(
                `/api/loans/${loan.id}/return/`,
                {
                    method: "POST",

                    credentials: "same-origin",

                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                        "X-CSRFToken": csrfToken
                    },

                    body: JSON.stringify({})
                }
            );

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    "Unable to return equipment."
                );
            }

            showSuccess(
                `${loan.equipment_name} returned successfully!`
            );

        } catch (error) {

            showError(error.message);

        } finally {

            returning = false;

            await loadLoans();
        }
    }

    // Filter loan records when the selection changes.
    statusFilter.addEventListener("change", () => {

        if (loadingState.classList.contains("d-none")) {
            renderLoans();
        }
    });

    // Load initial loan records.
    loadLoans();

});
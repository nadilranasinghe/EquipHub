document.addEventListener("DOMContentLoaded", () => {

    const details =
        document.getElementById("equipment-details");

    const equipmentId = details.dataset.equipmentId;

    const loadingState =
        document.getElementById("loading-state");

    const errorState =
        document.getElementById("error-state");

    const successState =
        document.getElementById("success-state");

    const borrowForm =
        document.getElementById("borrow-form");

    const borrowButton =
        document.getElementById("borrow-button");

    const agreement =
        document.getElementById("agreement");

    const csrfToken = borrowForm.querySelector(
        "[name=csrfmiddlewaretoken]"
    ).value;

    let equipment = null;
    let isBorrowing = false;

    // Display an error notification.
    function showError(message) {

        errorState.textContent = message;
        errorState.classList.remove("d-none");
    }

    // Display a successful borrowing notification.
    function showSuccess(message) {

        successState.textContent = message;
        successState.classList.remove("d-none");
    }

    // Update the borrowing button state.
    function updateBorrowButton() {

        borrowButton.disabled =
            !equipment ||
            !equipment.is_available ||
            !agreement.checked ||
            isBorrowing;

        if (isBorrowing) {

            borrowButton.textContent = "Borrowing...";

        } else if (equipment && !equipment.is_available) {

            borrowButton.textContent = "Out of Stock";

        } else {

            borrowButton.textContent = "Borrow Equipment";
        }
    }

    // Render equipment information safely.
    function renderEquipment() {

        document.getElementById(
            "equipment-name"
        ).textContent = equipment.name;

        document.getElementById(
            "equipment-category"
        ).textContent = equipment.category_name;

        document.getElementById(
            "equipment-description"
        ).textContent = equipment.description;

        document.getElementById(
            "total-quantity"
        ).textContent = equipment.total_quantity;

        document.getElementById(
            "available-quantity"
        ).textContent = equipment.available_quantity;

        const badge =
            document.getElementById("availability-badge");

        badge.textContent = equipment.is_available
            ? "Available"
            : "Out of stock";

        badge.className = equipment.is_available
            ? "badge bg-success mb-4"
            : "badge bg-danger mb-4";

        agreement.disabled = !equipment.is_available;

        details.classList.remove("d-none");

        updateBorrowButton();
    }

    // Retrieve equipment details from the REST API.
    async function loadEquipment() {

        loadingState.classList.remove("d-none");

        try {

            const response = await fetch(
                `/api/equipment/${equipmentId}/`,
                {
                    credentials: "same-origin",
                    headers: {
                        "Accept": "application/json"
                    }
                }
            );

            if (response.status === 404) {

                throw new Error("Equipment was not found.");
            }

            if (response.status === 403 ||
                response.status === 401) {

                throw new Error(
                    "Please sign in again."
                );
            }

            if (!response.ok) {

                throw new Error(
                    "Unable to retrieve equipment details."
                );
            }

            equipment = await response.json();

            renderEquipment();

        } catch (error) {

            equipment = null;
            updateBorrowButton();

            showError(error.message);

        } finally {

            loadingState.classList.add("d-none");
        }
    }

    // Enable borrowing only after accepting the agreement.
    agreement.addEventListener("change", updateBorrowButton);

    // Submit a borrowing request.
    borrowForm.addEventListener("submit", async event => {

        event.preventDefault();

        if (!equipment ||
            !equipment.is_available ||
            !agreement.checked ||
            isBorrowing) {

            return;
        }

        const confirmed = window.confirm(
            `Borrow one unit of ${equipment.name} for 14 days?`
        );

        if (!confirmed) {
            return;
        }

        errorState.classList.add("d-none");
        successState.classList.add("d-none");

        isBorrowing = true;
        updateBorrowButton();

        try {

            const response = await fetch(
                "/api/loans/borrow/",
                {
                    method: "POST",
                    credentials: "same-origin",

                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                        "X-CSRFToken": csrfToken
                    },

                    body: JSON.stringify({
                        equipment_id: Number(equipmentId)
                    })
                }
            );

            if (response.status === 403 ||
                response.status === 401) {

                throw new Error(
                    "Your session may have expired. Please sign in again."
                );
            }

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.detail || "Unable to borrow equipment."
                );
            }

            const dueDate = new Date(
                data.due_date
            ).toLocaleDateString();

            showSuccess(
                `Equipment borrowed successfully! ` +
                `Your return due date is ${dueDate}.`
            );

            agreement.checked = false;

        } catch (error) {

            showError(error.message);

        } finally {

            // Refresh inventory after the borrowing attempt.
            await loadEquipment();

            isBorrowing = false;
            updateBorrowButton();
        }
    });

    loadEquipment();

});
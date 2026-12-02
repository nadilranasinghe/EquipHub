document.addEventListener("DOMContentLoaded", () => {

    const form =
        document.getElementById("equipment-form");

    const equipmentId =
        document.getElementById("equipment-id");

    const nameInput =
        document.getElementById("equipment-name");

    const categoryInput =
        document.getElementById("equipment-category");

    const descriptionInput =
        document.getElementById("equipment-description");

    const quantityInput =
        document.getElementById("total-quantity");

    const table =
        document.getElementById("equipment-table");

    const saveButton =
        document.getElementById("save-button");

    let busy = false;

    // Retrieve available categories.
    async function loadCategories() {

        const categories = await AdminAPI.getAll(
            "/api/categories/"
        );

        categoryInput.replaceChildren();

        const placeholder = document.createElement("option");

        placeholder.value = "";
        placeholder.textContent = "Select a category";

        categoryInput.appendChild(placeholder);

        categories.forEach(category => {

            const option = document.createElement("option");

            option.value = category.id;
            option.textContent = category.name;

            categoryInput.appendChild(option);
        });
    }

    // Reset the equipment form.
    function resetForm() {

        form.reset();
        equipmentId.value = "";

        document.getElementById(
            "form-title"
        ).textContent = "Add Equipment";
    }

    // Populate the form for editing.
    function editEquipment(equipment) {

        if (busy) return;

        equipmentId.value = equipment.id;
        nameInput.value = equipment.name;
        categoryInput.value = equipment.category;

        descriptionInput.value =
            equipment.description;

        quantityInput.value =
            equipment.total_quantity;

        document.getElementById(
            "form-title"
        ).textContent = "Edit Equipment";

        form.scrollIntoView({
            behavior: "smooth"
        });

        nameInput.focus();
    }

    // Retrieve and render inventory records.
    async function loadEquipment() {

        const loading =
            document.getElementById("loading-state");

        loading.classList.remove("d-none");

        table.replaceChildren();

        try {

            const equipment = await AdminAPI.getAll(
                "/api/equipment/"
            );

            if (equipment.length === 0) {

                const row = document.createElement("tr");
                const cell = AdminAPI.createCell(
                    "No equipment records found."
                );

                cell.colSpan = 5;
                row.appendChild(cell);
                table.appendChild(row);
            }

            equipment.forEach(item => {

                const row = document.createElement("tr");

                const actions = document.createElement("td");

                const editButton = AdminAPI.createButton(
                    "Edit",
                    "btn btn-sm btn-outline-primary me-2",
                    () => editEquipment(item)
                );

                const deleteButton = AdminAPI.createButton(
                    "Delete",
                    "btn btn-sm btn-outline-danger",
                    () => deleteEquipment(item)
                );

                actions.append(editButton, deleteButton);

                row.append(
                    AdminAPI.createCell(item.name),
                    AdminAPI.createCell(item.category_name),
                    AdminAPI.createCell(item.total_quantity),
                    AdminAPI.createCell(item.available_quantity),
                    actions
                );

                table.appendChild(row);
            });

        } catch (error) {

            AdminAPI.notify(error.message, false);

        } finally {

            loading.classList.add("d-none");
        }
    }

    // Create or update equipment.
    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (busy) return;

        busy = true;
        saveButton.disabled = true;

        const id = equipmentId.value;

        const payload = {
            name: nameInput.value.trim(),
            category: Number(categoryInput.value),
            description: descriptionInput.value.trim(),
            total_quantity: Number(quantityInput.value)
        };

        try {

            await AdminAPI.request(
                id
                    ? `/api/equipment/${id}/`
                    : "/api/equipment/",

                id ? "PATCH" : "POST",

                payload
            );

            AdminAPI.notify(
                id
                    ? "Equipment updated successfully."
                    : "Equipment created successfully."
            );

            resetForm();

            await loadEquipment();

        } catch (error) {

            AdminAPI.notify(error.message, false);

        } finally {

            busy = false;
            saveButton.disabled = false;
        }
    });

    // Delete equipment after confirmation.
    async function deleteEquipment(equipment) {

        if (busy) return;

        if (!window.confirm(
            `Delete ${equipment.name}?`
        )) {
            return;
        }

        busy = true;

        try {

            await AdminAPI.request(
                `/api/equipment/${equipment.id}/`,
                "DELETE"
            );

            AdminAPI.notify(
                "Equipment deleted successfully."
            );

            resetForm();

            await loadEquipment();

        } catch (error) {

            AdminAPI.notify(error.message, false);

        } finally {

            busy = false;
        }
    }

    document.getElementById(
        "cancel-button"
    ).addEventListener("click", () => {
        if (!busy) resetForm();
    });

    async function initialize() {

        try {

            await loadCategories();
            await loadEquipment();

        } catch (error) {

            AdminAPI.notify(error.message, false);
        }
    }

    initialize();

});
document.addEventListener("DOMContentLoaded", () => {

    const form =
        document.getElementById("category-form");

    const categoryId =
        document.getElementById("category-id");

    const nameInput =
        document.getElementById("category-name");

    const table =
        document.getElementById("category-table");

    const saveButton =
        document.getElementById("save-button");

    let busy = false;

    function resetForm() {

        form.reset();
        categoryId.value = "";

        document.getElementById(
            "form-title"
        ).textContent = "Add Category";
    }

    function editCategory(category) {

        if (busy) return;

        categoryId.value = category.id;
        nameInput.value = category.name;

        document.getElementById(
            "form-title"
        ).textContent = "Edit Category";

        nameInput.focus();
    }

    async function loadCategories() {

        try {

            const categories = await AdminAPI.getAll(
                "/api/categories/"
            );

            table.replaceChildren();

            if (categories.length === 0) {

                const row = document.createElement("tr");
                const cell = AdminAPI.createCell(
                    "No categories found."
                );

                cell.colSpan = 3;
                row.appendChild(cell);
                table.appendChild(row);
            }

            categories.forEach(category => {

                const row = document.createElement("tr");

                const actions = document.createElement("td");

                actions.append(

                    AdminAPI.createButton(
                        "Edit",
                        "btn btn-sm btn-outline-primary me-2",
                        () => editCategory(category)
                    ),

                    AdminAPI.createButton(
                        "Delete",
                        "btn btn-sm btn-outline-danger",
                        () => deleteCategory(category)
                    )
                );

                row.append(
                    AdminAPI.createCell(category.id),
                    AdminAPI.createCell(category.name),
                    actions
                );

                table.appendChild(row);
            });

        } catch (error) {

            AdminAPI.notify(error.message, false);
        }
    }

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (busy) return;

        busy = true;
        saveButton.disabled = true;

        const id = categoryId.value;

        try {

            await AdminAPI.request(

                id
                    ? `/api/categories/${id}/`
                    : "/api/categories/",

                id ? "PATCH" : "POST",

                {
                    name: nameInput.value.trim()
                }
            );

            AdminAPI.notify(
                id
                    ? "Category updated successfully."
                    : "Category created successfully."
            );

            resetForm();
            await loadCategories();

        } catch (error) {

            AdminAPI.notify(error.message, false);

        } finally {

            busy = false;
            saveButton.disabled = false;
        }
    });

    async function deleteCategory(category) {

        if (busy) return;

        if (!window.confirm(
            `Delete category ${category.name}?`
        )) {
            return;
        }

        busy = true;

        try {

            await AdminAPI.request(
                `/api/categories/${category.id}/`,
                "DELETE"
            );

            AdminAPI.notify(
                "Category deleted successfully."
            );

            resetForm();
            await loadCategories();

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

    loadCategories();

});
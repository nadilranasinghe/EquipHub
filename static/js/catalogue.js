document.addEventListener("DOMContentLoaded", () => {

    const equipmentList =
        document.getElementById("equipment-list");

    const filterForm =
        document.getElementById("filter-form");

    const searchInput =
        document.getElementById("search-input");

    const categoryFilter =
        document.getElementById("category-filter");

    const availabilityFilter =
        document.getElementById("availability-filter");

    const orderingFilter =
        document.getElementById("ordering-filter");

    const loadingState =
        document.getElementById("loading-state");

    const errorState =
        document.getElementById("error-state");

    const emptyState =
        document.getElementById("empty-state");

    const resultsCount =
        document.getElementById("results-count");

    const previousButton =
        document.getElementById("previous-button");

    const nextButton =
        document.getElementById("next-button");

    const pageInfo =
        document.getElementById("page-info");

    const resetButton =
        document.getElementById("reset-button");

    let currentPage = 1;
    let requestController = null;

    
    async function fetchJSON(url, signal) {

        const response = await fetch(url, {
            credentials: "same-origin",
            headers: {
                "Accept": "application/json"
            },
            signal: signal
        });

        if (response.status === 403 ||
            response.status === 401) {

            throw new Error(
                "Your session may have expired. Please sign in again."
            );
        }

        if (!response.ok) {
            throw new Error(
                `Request failed (${response.status}).`
            );
        }

        return await response.json();
    }

    
    async function loadCategories() {

        let url = "/api/categories/";

        try {

            while (url) {

                const data = await fetchJSON(url);

                data.results.forEach(category => {

                    const option =
                        document.createElement("option");

                    option.value = category.id;
                    option.textContent = category.name;

                    categoryFilter.appendChild(option);
                });

                url = data.next;
            }

        } catch (error) {

            categoryFilter.disabled = true;

            showError(
                "Unable to load categories. " + error.message
            );
        }
    }

    
    function buildURL() {

        const params = new URLSearchParams();

        params.set("page", currentPage);

        if (searchInput.value.trim()) {
            params.set("search", searchInput.value.trim());
        }

        if (categoryFilter.value) {
            params.set("category", categoryFilter.value);
        }

        if (availabilityFilter.value) {
            params.set("available", availabilityFilter.value);
        }

        params.set("ordering", orderingFilter.value);

        return `/api/equipment/?${params.toString()}`;
    }

    
    function showError(message) {

        errorState.textContent = message;
        errorState.classList.remove("d-none");
    }

    
    function createEquipmentCard(equipment) {

        const column = document.createElement("div");
        column.className = "col-md-6 col-lg-4";

        const card = document.createElement("article");
        card.className = "card equipment-card h-100";

        const body = document.createElement("div");
        body.className = "card-body d-flex flex-column";

        const category = document.createElement("p");
        category.className = "text-muted small mb-2";
        category.textContent = equipment.category_name;

        const title = document.createElement("h2");
        title.className = "h5 fw-bold";
        title.textContent = equipment.name;

        const description = document.createElement("p");
        description.className = "text-muted";
        description.textContent = equipment.description;

        const badge = document.createElement("span");

        badge.className = equipment.is_available
            ? "badge bg-success align-self-start mb-3"
            : "badge bg-danger align-self-start mb-3";

        badge.textContent = equipment.is_available
            ? "Available"
            : "Out of stock";

        const quantity = document.createElement("p");

        quantity.textContent =
            `${equipment.available_quantity} of ` +
            `${equipment.total_quantity} units available`;

        const button = document.createElement("button");

        button.className = "btn btn-primary mt-auto";
        button.type = "button";

        button.textContent = equipment.is_available
            ? "View Details (Coming Soon)"
            : "Unavailable";

        
        button.disabled = true;

        body.append(
            category,
            title,
            description,
            badge,
            quantity,
            button
        );

        card.appendChild(body);
        column.appendChild(card);

        return column;
    }

    
    async function loadEquipment() {

        if (requestController) {
            requestController.abort();
        }

        const controller = new AbortController();
        requestController = controller;

        loadingState.classList.remove("d-none");
        errorState.classList.add("d-none");
        emptyState.classList.add("d-none");

        equipmentList.replaceChildren();
        resultsCount.textContent = "";

        previousButton.disabled = true;
        nextButton.disabled = true;

        try {

            const data = await fetchJSON(
                buildURL(),
                controller.signal
            );

            if (controller.signal.aborted) {
                return;
            }

            resultsCount.textContent =
                `${data.count} equipment record(s) found`;

            if (data.results.length === 0) {

                emptyState.classList.remove("d-none");

            } else {

                data.results.forEach(equipment => {

                    equipmentList.appendChild(
                        createEquipmentCard(equipment)
                    );
                });
            }

            previousButton.disabled = !data.previous;
            nextButton.disabled = !data.next;

            const totalPages = Math.max(
                1,
                Math.ceil(data.count / 6)
            );

            pageInfo.textContent =
                `Page ${currentPage} of ${totalPages}`;

        } catch (error) {

            if (error.name !== "AbortError") {

                showError(
                    "Unable to load equipment. " +
                    error.message
                );
            }

        } finally {

            if (requestController === controller) {

                loadingState.classList.add("d-none");
            }
        }
    }

    
    filterForm.addEventListener("submit", event => {

        event.preventDefault();

        currentPage = 1;
        loadEquipment();
    });

    
    resetButton.addEventListener("click", () => {

        filterForm.reset();

        currentPage = 1;
        loadEquipment();
    });

    
    previousButton.addEventListener("click", () => {

        if (currentPage > 1) {

            currentPage--;
            loadEquipment();
        }
    });

    
    nextButton.addEventListener("click", () => {

        currentPage++;
        loadEquipment();
    });

    
    async function initialize() {

        await loadEquipment();
        await loadCategories();
    }

    initialize();
});
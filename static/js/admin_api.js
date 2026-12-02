const AdminAPI = {

    async request(url, method = "GET", body = null) {

        const headers = {
            "Accept": "application/json"
        };

        const options = {
            method: method,
            credentials: "same-origin",
            headers: headers
        };

        if (method !== "GET") {

            const csrfToken = document.querySelector(
                "[name=csrfmiddlewaretoken]"
            ).value;

            headers["X-CSRFToken"] = csrfToken;
            headers["Content-Type"] = "application/json";
        }

        if (body !== null) {
            options.body = JSON.stringify(body);
        }

        const response = await fetch(url, options);

        if (response.status === 204) {
            return null;
        }

        const data = await response.json();

        if (!response.ok) {

            const message = data.detail ||
                Object.entries(data).map(
                    ([field, errors]) =>
                        `${field}: ${errors}`
                ).join(" | ");

            throw new Error(message || "Request failed.");
        }

        return data;
    },

    async getAll(url) {

        const records = [];

        while (url) {

            const data = await this.request(url);

            records.push(...data.results);

            url = data.next;
        }

        return records;
    },

    notify(message, success = true) {

        const notification =
            document.getElementById("notification");

        notification.className = success
            ? "alert alert-success"
            : "alert alert-danger";

        notification.textContent = message;
    },

    createCell(value) {

        const cell = document.createElement("td");
        cell.textContent = value;

        return cell;
    },

    createButton(text, className, callback) {

        const button = document.createElement("button");

        button.type = "button";
        button.className = className;
        button.textContent = text;

        button.addEventListener("click", callback);

        return button;
    }
};
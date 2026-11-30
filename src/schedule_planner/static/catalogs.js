
const panel = document.getElementById("catalog-panel");
const form = document.getElementById("catalog-form");
const formTitle = document.getElementById("form-title");
const idInput = document.getElementById("catalog-id");
const valueInput = document.getElementById("catalog-value");
const submitButton = document.getElementById("submit-button");
const cancelButton = document.getElementById("cancel-button");
const errorBox = document.getElementById("form-error");

const endpoint = panel.dataset.endpoint;
const field = panel.dataset.field;

let editingId = null;
let pending = false;


function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = false;
}


function clearError() {
    errorBox.textContent = "";
    errorBox.hidden = true;
}


function resetForm() {
    editingId = null;

    form.reset();
    idInput.readOnly = false;

    formTitle.textContent = "Добавление записи";
    submitButton.textContent = "Добавить";
    cancelButton.hidden = true;

    clearError();
}


function startEditing(row) {
    editingId = row.dataset.id;

    idInput.value = editingId;
    idInput.readOnly = true;
    valueInput.value = row.dataset.value;

    formTitle.textContent = "Редактирование записи";
    submitButton.textContent = "Сохранить";
    cancelButton.hidden = false;

    clearError();
    valueInput.focus();
}


async function changeCatalog(path, method, data = undefined) {
    if (pending) {
        return;
    }

    pending = true;
    submitButton.disabled = true;
    clearError();

    try {
        await requestApi(path, method, data);
        window.location.reload();
    } catch (error) {
        showError(error.message);
    } finally {
        pending = false;
        submitButton.disabled = false;
    }
}


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (pending) {
        return;
    }

    const id = Number(idInput.value);
    const value = valueInput.value.trim();

    if (!Number.isSafeInteger(id) || id <= 0) {
        showError("Укажите корректный положительный идентификатор.");
        return;
    }

    if (!value) {
        showError("Текстовое поле не должно быть пустым.");
        return;
    }

    const data = {
        id,
        [field]: value,
    };

    if (editingId === null) {
        await changeCatalog(endpoint, "POST", data);
    } else {
        await changeCatalog(
            `${endpoint}/${editingId}`,
            "PUT",
            data,
        );
    }
});


cancelButton.addEventListener("click", () => {
    if (!pending) {
        resetForm();
    }
});


panel.addEventListener("click", async (event) => {
    if (pending) {
        return;
    }

    const button = event.target.closest("button[data-action]");

    if (!button) {
        return;
    }

    const row = button.closest("tr");

    if (button.dataset.action === "edit") {
        startEditing(row);
    }

    if (button.dataset.action === "delete") {
        const confirmed = window.confirm(
            `Удалить запись «${row.dataset.value}»?`
        );

        if (confirmed) {
            await changeCatalog(
                `${endpoint}/${row.dataset.id}`,
                "DELETE",
            );
        }
    }
});

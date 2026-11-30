
const form = document.getElementById("lesson-form");
const formTitle = document.getElementById("lesson-form-title");
const submitButton = document.getElementById("lesson-submit");
const cancelButton = document.getElementById("lesson-cancel");
const errorBox = document.getElementById("lesson-error");
const filterForm = document.getElementById("filter-form");
const lessonsTable = document.getElementById("lessons-table");

const idInput = document.getElementById("lesson-id");
const teacherInput = document.getElementById("lesson-teacher");
const groupInput = document.getElementById("lesson-group");
const subjectInput = document.getElementById("lesson-subject");
const classroomInput = document.getElementById("lesson-classroom");
const dayInput = document.getElementById("lesson-day");
const startInput = document.getElementById("lesson-start");
const endInput = document.getElementById("lesson-end");

let editingId = null;
let pending = false;


function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = false;
    errorBox.scrollIntoView({
        behavior: "smooth",
        block: "nearest",
    });
}


function clearError() {
    errorBox.textContent = "";
    errorBox.hidden = true;
}


function resetForm() {
    editingId = null;

    form.reset();
    idInput.readOnly = false;

    formTitle.textContent = "Добавление занятия";
    submitButton.textContent = "Добавить занятие";
    cancelButton.hidden = true;

    clearError();
}


function startEditing(row) {
    editingId = row.dataset.id;

    idInput.value = editingId;
    idInput.readOnly = true;

    teacherInput.value = row.dataset.teacherId;
    groupInput.value = row.dataset.groupId;
    subjectInput.value = row.dataset.subjectId;
    classroomInput.value = row.dataset.classroomId;
    dayInput.value = row.dataset.day;
    startInput.value = row.dataset.start;
    endInput.value = row.dataset.end;

    formTitle.textContent = "Редактирование занятия";
    submitButton.textContent = "Сохранить изменения";
    cancelButton.hidden = false;

    clearError();

    form.scrollIntoView({
        behavior: "smooth",
        block: "start",
    });
}


async function changeLesson(path, method, data = undefined) {
    if (pending) {
        return;
    }

    pending = true;
    submitButton.disabled = true;
    clearError();

    try {
        await requestApi(path, method, data);

        if (method === "DELETE") {
            window.location.reload();
        } else {
            window.location.assign("/");
        }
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

    const data = {
        id: Number(idInput.value),
        teacher_id: Number(teacherInput.value),
        group_id: Number(groupInput.value),
        subject_id: Number(subjectInput.value),
        classroom_id: Number(classroomInput.value),
        day_of_week: dayInput.value,
        start_time: startInput.value,
        end_time: endInput.value,
    };

    const ids = [
        data.id,
        data.teacher_id,
        data.group_id,
        data.subject_id,
        data.classroom_id,
    ];

    if (ids.some((id) => !Number.isSafeInteger(id) || id <= 0)) {
        showError("Укажите корректные идентификаторы.");
        return;
    }

    if (!data.day_of_week || !data.start_time || !data.end_time) {
        showError("Заполните все обязательные поля.");
        return;
    }

    if (editingId === null) {
        await changeLesson("/lessons", "POST", data);
    } else {
        await changeLesson(
            `/lessons/${editingId}`,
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


filterForm.addEventListener("submit", (event) => {
    event.preventDefault();

    if (pending) {
        return;
    }

    const params = new URLSearchParams();

    for (const [name, value] of new FormData(filterForm)) {
        if (value !== "") {
            params.set(name, value);
        }
    }

    const query = params.toString();

    window.location.assign(
    query ? `/?${query}#schedule-results` : "/#schedule-results"
);
});


if (lessonsTable) {
    lessonsTable.addEventListener("click", async (event) => {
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
                `Удалить занятие с ID ${row.dataset.id}?`
            );

            if (confirmed) {
                await changeLesson(
                    `/lessons/${row.dataset.id}`,
                    "DELETE",
                );
            }
        }
    });
}

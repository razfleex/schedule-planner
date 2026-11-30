
async function requestApi(path, method, data = undefined) {
    const options = { method };

    if (data !== undefined) {
        options.headers = {
            "Content-Type": "application/json",
        };
        options.body = JSON.stringify(data);
    }

    let response;

    try {
        response = await fetch(path, options);
    } catch {
        throw new Error("Не удалось связаться с сервером.");
    }

    if (!response.ok) {
        let detail;

        try {
            const error = await response.json();
            detail = error.detail;
        } catch {
            detail = null;
        }

        if (typeof detail === "string") {
            throw new Error(detail);
        }

        if (Array.isArray(detail)) {
            throw new Error(
                detail.map((item) => item.msg).join("; ")
            );
        }

        throw new Error(`Ошибка запроса: ${response.status}`);
    }

    if (response.status === 204) {
        return null;
    }

    return await response.json();
}

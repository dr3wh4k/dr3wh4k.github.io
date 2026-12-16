const filters = document.querySelector(".filters");
if (filters) {
    const search = filters.querySelector("input");
    const year = filters.querySelector("select");
    const buttons = [...filters.querySelectorAll("button[data-category]")];
    const cards = [...document.querySelectorAll(".post-card")];
    const status = document.querySelector("#search-status");
    const empty = document.querySelector("#no-posts");
    let category = "";

    function markCategory() {
        for (const button of buttons) {
            button.setAttribute("aria-pressed", String(button.dataset.category === category));
        }
    }

    function normalize(text) {
        return text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
    }

    function update() {
        const words = normalize(search.value).trim().split(/\s+/).filter(Boolean);
        let visible = 0;
        for (const card of cards) {
            const matchesCategory = !category || card.dataset.category === category;
            const matchesYear = !year.value || card.dataset.year === year.value;
            const content = normalize(card.textContent);
            const matchesSearch = words.every(word => content.includes(word));
            card.hidden = !(matchesCategory && matchesYear && matchesSearch);
            if (!card.hidden) visible++;
        }
        empty.hidden = visible !== 0;
        status.textContent = visible === 1 ? "1 publicación" : `${visible} publicaciones`;
    }

    function restoreFilters() {
        const params = new URLSearchParams(window.location.search);
        search.value = params.get("q") || "";
        const requestedYear = params.get("year");
        year.value = [...year.options].some(option => option.value === requestedYear) ? requestedYear : "";
        const requestedCategory = params.get("topic");
        category = buttons.some(button => button.dataset.category === requestedCategory) ? requestedCategory : "";
        markCategory();
        update();
    }

    function updateAndShare() {
        update();
        const url = new URL(window.location.href);
        for (const [key, value] of [["q", search.value.trim()], ["year", year.value], ["topic", category]]) {
            if (value) {
                url.searchParams.set(key, value);
            } else {
                url.searchParams.delete(key);
            }
        }
        if (url.href !== window.location.href) {
            window.history.replaceState(window.history.state, "", url);
        }
    }

    filters.hidden = false;
    search.addEventListener("input", updateAndShare);
    year.addEventListener("change", updateAndShare);
    for (const button of buttons) {
        button.addEventListener("click", () => {
            category = button.dataset.category;
            markCategory();
            updateAndShare();
        });
    }
    window.addEventListener("popstate", restoreFilters);
    restoreFilters();
}
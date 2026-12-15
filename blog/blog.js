const filters = document.querySelector(".filters");
if (filters) {
    const search = filters.querySelector("input");
    const year = filters.querySelector("select");
    const buttons = [...filters.querySelectorAll("button[data-category]")];
    const cards = [...document.querySelectorAll(".post-card")];
    const status = document.querySelector("#search-status");
    const empty = document.querySelector("#no-posts");
    let category = "";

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

    filters.hidden = false;
    search.addEventListener("input", update);
    year.addEventListener("change", update);
    for (const button of buttons) {
        button.addEventListener("click", () => {
            category = button.dataset.category;
            for (const item of buttons) item.setAttribute("aria-pressed", String(item === button));
            update();
        });
    }
    update();
}

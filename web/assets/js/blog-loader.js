// Seznam clanku je v HTML staticky (nastroje/generuj-vypisy.py, viditelny i bez JS).
// Tento skript ho po nacteni articles.json prekresli a pridava filtry a strankovani.
document.addEventListener('DOMContentLoaded', async () => {
    const articlesContainer = document.getElementById('articles-container');
    const paginationContainer = document.querySelector('.pagination-container');
    const filterButtons = document.querySelectorAll('.filter-btn');
    const lang = document.documentElement.lang || 'cs'; // Detect language

    let allArticles = [];
    const articlesPerPage = 9;
    let currentPage = 1;
    let currentFilteredArticles = [];
    let currentFilter = 'all';
    let isFirstLoad = true; // Declared at the top to avoid TDZ ReferenceError when displayPage runs

    // --- Pamet stavu filtru a stranky (URL + sessionStorage) ---
    // Stav se propisuje do URL (?filtr=...&strana=...). Kazde prepnuti stranky
    // nebo filtru uzivatelem vytvori novy zaznam v historii (pushState), takze
    // tlacitko Zpet / Backspace vraci postupne na predchozi strany blogu.
    // Pri prichodu ze clanku pres staticky odkaz "Zpet na prehled" se stav
    // obnovi ze sessionStorage.
    const STATE_KEY = 'blogListState';

    function buildUrl(filter, page) {
        const params = new URLSearchParams();
        if (filter !== 'all') params.set('filtr', filter);
        if (page > 1) params.set('strana', page);
        const query = params.toString();
        return window.location.pathname + (query ? '?' + query : '');
    }

    // historyMode: 'push' = novy zaznam (klik uzivatele),
    //              'replace' = prepsat aktualni (prvni nacteni),
    //              'none' = URL nemenit (navrat tlacitkem Zpet)
    function saveState(historyMode) {
        try {
            sessionStorage.setItem(STATE_KEY, JSON.stringify({ filter: currentFilter, page: currentPage }));
        } catch (e) { /* soukromy rezim apod. */ }
        if (historyMode === 'none') return;
        const url = buildUrl(currentFilter, currentPage);
        const state = { blog: true, filter: currentFilter, page: currentPage };
        const currentUrl = window.location.pathname + window.location.search;
        if (historyMode === 'push' && url !== currentUrl) {
            history.pushState(state, '', url);
        } else {
            history.replaceState(state, '', url);
        }
    }

    function getInitialState() {
        const params = new URLSearchParams(window.location.search);
        if (params.has('filtr') || params.has('strana')) {
            return {
                filter: params.get('filtr') || 'all',
                page: parseInt(params.get('strana'), 10) || 1
            };
        }
        // Prichod ze clanku (staticky odkaz zpet) -> obnovit posledni stav
        try {
            const cameFromArticle = document.referrer &&
                document.referrer.indexOf(window.location.host) !== -1 &&
                document.referrer.indexOf('/blog/') !== -1;
            if (cameFromArticle) {
                const saved = JSON.parse(sessionStorage.getItem(STATE_KEY));
                if (saved && saved.filter) return { filter: saved.filter, page: saved.page || 1 };
            }
        } catch (e) { /* ignorovat */ }
        return { filter: 'all', page: 1 };
    }

    function applyFilter(filterValue) {
        currentFilter = filterValue;
        filterButtons.forEach(b => b.classList.toggle('active', b.getAttribute('data-filter') === filterValue));
        if (filterValue === 'all' || filterValue === 'vsechny') {
            currentFilteredArticles = allArticles;
        } else {
            currentFilteredArticles = allArticles.filter(article => article.category === filterValue);
        }
    }

    // Translations
    const translations = {
        cs: { readMore: "Přečíst celý článek", published: "Publikováno", prev: "&laquo; Předchozí", next: "Další &raquo;" },
        en: { readMore: "Read the full article", published: "Published", prev: "&laquo; Previous", next: "Next &raquo;" }
    };
    const t = translations[lang] || translations.en;

    // Texty z JSON vkladame do HTML -> escapovat (uvozovky v titulku by rozbily atribut alt)
    const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

    try {
        const response = await fetch('assets/data/articles.json');
        if (!response.ok) throw new Error('Failed to load articles');
        let data = await response.json();

        // Filter out articles that don't have content for current language
        allArticles = data.filter(article => article[lang]);
        currentFilteredArticles = allArticles;

        // Obnoveni stavu (URL parametry / navrat ze clanku), jinak vychozi
        const initial = getInitialState();
        applyFilter(initial.filter);
        const totalPages = Math.max(1, Math.ceil(currentFilteredArticles.length / articlesPerPage));
        const startPage = Math.min(Math.max(1, initial.page), totalPages);

        // Initial render (do not scroll, prepsat aktualni zaznam historie)
        displayPage(startPage, currentFilteredArticles, false, 'replace');

    } catch (error) {
        console.error('Error loading articles:', error);
        // Staticky vypis z HTML (nastroje/generuj-vypisy.py) zustane, jen zobrazime vsechny karty
        document.documentElement.classList.remove('js');
        if (!articlesContainer.querySelector('.article-card')) {
            articlesContainer.innerHTML = '<p>Error loading articles. Please try again later.</p>';
        }
    }

    // Filter Logic
    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            applyFilter(btn.getAttribute('data-filter'));
            // Do not scroll when switching filters as requested by user
            displayPage(1, currentFilteredArticles, false, 'push');
        });
    });

    // Tlacitko Zpet / Vpred v prohlizeci -> vykreslit stav z URL
    window.addEventListener('popstate', () => {
        if (!allArticles.length) return;
        const params = new URLSearchParams(window.location.search);
        applyFilter(params.get('filtr') || 'all');
        const totalPages = Math.max(1, Math.ceil(currentFilteredArticles.length / articlesPerPage));
        const page = Math.min(Math.max(1, parseInt(params.get('strana'), 10) || 1), totalPages);
        displayPage(page, currentFilteredArticles, false, 'none');
        articlesContainer.scrollIntoView({ behavior: 'auto', block: 'start' });
    });

    function displayPage(page, articles, shouldScroll = false, historyMode = 'push') {
        currentPage = page;
        const start = (page - 1) * articlesPerPage;
        const end = start + articlesPerPage;
        const paginatedArticles = articles.slice(start, end);

        renderArticles(paginatedArticles);
        renderPagination(articles.length, page);
        saveState(historyMode);

        // Scroll to top of articles only if explicitly requested (e.g., pagination clicks)
        if (!isFirstLoad && shouldScroll) {
            articlesContainer.scrollIntoView({ behavior: 'smooth' });
        }
        isFirstLoad = false;
    }

    function renderArticles(articles) {
        articlesContainer.innerHTML = '';

        if (articles.length === 0) {
            articlesContainer.innerHTML = '<p style="text-align:center; width:100%;">Žádné články nenalezeny. / No articles found.</p>';
            return;
        }

        articles.forEach(article => {
            const data = article[lang];

            const card = document.createElement('article');
            card.className = 'article-card';
            card.setAttribute('data-category', article.category);

            // Date formatting
            const dateObj = new Date(article.date);
            const dateStr = dateObj.toLocaleDateString(lang === 'cs' ? 'cs-CZ' : 'en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });

            // Image selection (support localized image if available)
            const imageSrc = (lang === 'en' && article.image_en) ? article.image_en : article.image;

            // Fotky, ktere se nesmi orezat (Jirka Urban): "imageFit": "contain" v articles.json
            const imageClass = article.imageFit === 'contain' ? 'article-image article-image--full' : 'article-image';

            card.innerHTML = `
                <div class="${imageClass}">
                    <img src="${esc(imageSrc)}" alt="${esc(data.title)}" loading="lazy">
                </div>
                <div class="article-content">
                    <p class="article-meta">${t.published}: ${dateStr}</p>
                    <h2><a href="${esc(data.link)}">${esc(data.title)}</a></h2>
                    <p class="article-excerpt">${esc(data.excerpt)}</p>
                    <a href="${esc(data.link)}" class="read-more-btn">${t.readMore}</a>
                </div>
            `;
            articlesContainer.appendChild(card);
        });
    }

    // Ctrl/Cmd/Shift/prostredni tlacitko -> nechat prohlizec otevrit odkaz v nove zalozce
    const isModifiedClick = e => e.ctrlKey || e.metaKey || e.shiftKey || e.button === 1;

    function renderPagination(totalItems, page) {
        if (!paginationContainer) return;
        paginationContainer.innerHTML = '';

        const totalPages = Math.ceil(totalItems / articlesPerPage);

        if (totalPages <= 1) {
            paginationContainer.style.display = 'none';
            return;
        }
        paginationContainer.style.display = 'block'; // Ensure it's visible if hidden before

        // Prev Button
        const prevButton = document.createElement('a');
        prevButton.href = page > 1 ? buildUrl(currentFilter, page - 1) : '#';
        prevButton.innerHTML = t.prev;
        if (page === 1) prevButton.classList.add('disabled');
        prevButton.addEventListener('click', (e) => {
            if (isModifiedClick(e) && page > 1) return;
            e.preventDefault();
            if (page > 1) displayPage(page - 1, currentFilteredArticles, true);
        });
        paginationContainer.appendChild(prevButton);

        // Page Numbers
        for (let i = 1; i <= totalPages; i++) {
            const pageButton = document.createElement('a');
            pageButton.href = buildUrl(currentFilter, i);
            pageButton.innerText = i;
            if (i === page) {
                pageButton.classList.add('active');
                pageButton.setAttribute('aria-current', 'page');
            }
            pageButton.addEventListener('click', (e) => {
                if (isModifiedClick(e)) return;
                e.preventDefault();
                if (i === page) return;
                displayPage(i, currentFilteredArticles, true);
            });
            paginationContainer.appendChild(pageButton);
        }

        // Next Button
        const nextButton = document.createElement('a');
        nextButton.href = page < totalPages ? buildUrl(currentFilter, page + 1) : '#';
        nextButton.innerHTML = t.next;
        if (page === totalPages) nextButton.classList.add('disabled');
        nextButton.addEventListener('click', (e) => {
            if (isModifiedClick(e) && page < totalPages) return;
            e.preventDefault();
            if (page < totalPages) displayPage(page + 1, currentFilteredArticles, true);
        });
        paginationContainer.appendChild(nextButton);
    }
});

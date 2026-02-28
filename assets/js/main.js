document.addEventListener('DOMContentLoaded', () => {

    // 1. DEFINE ALL DATA SOURCES
    const dataSources = [
        '/data/apartments.json',
        '/data/villas.json',
        '/data/plots.json',
        '/data/offices.json', // Commercial
        '/data/pgdata.json',  // PG
        '/data/properties.json' // Extra/Mixed
    ];

    let masterList = []; // This will hold EVERYTHING
    const container = document.getElementById('property-list-container');

    // Filter Buttons (Chips)
    const filterChips = document.querySelectorAll('.filter-chip');

    // 2. LOAD & COMBINE DATA
    async function init() {
        try {
            // Fetch all files in parallel
            const promises = dataSources.map(url =>
                fetch(url).then(res => res.ok ? res.json() : null).catch(e => null)
            );

            const results = await Promise.all(promises);

            // Combine into one array
            results.forEach(fileData => {
                if (!fileData) return;
                const items = Array.isArray(fileData) ? fileData : Object.values(fileData);
                masterList = masterList.concat(items);
            });

            // --- CHANGE STARTS HERE ---

            // 1. Check if we have filter chips
            if (filterChips.length > 0) {
                // 2. Find the chip that says "New Launch" (case insensitive)
                const defaultChip = Array.from(filterChips).find(chip =>
                    chip.innerText.trim().toLowerCase() === 'new launch'
                );

                if (defaultChip) {
                    // 3. If found, click it automatically to load New Launches
                    defaultChip.click();
                } else {
                    // Fallback: If no "New Launch" button exists, show random All
                    masterList.sort(() => Math.random() - 0.5);
                    renderProperties(masterList);
                }
            } else {
                renderProperties(masterList);
            }

            // --- CHANGE ENDS HERE ---

        } catch (error) {
            console.error("Data Load Error:", error);
            container.innerHTML = `<div class="col-12 text-center text-danger">Failed to load properties.</div>`;
        }
    }

    // 3. FILTER LOGIC (Clicking Chips)
    if (filterChips) {
        filterChips.forEach(chip => {
            chip.addEventListener('click', function () {
                // UI: Update Active State
                filterChips.forEach(c => c.classList.remove('active', 'bg-dark', 'text-white'));
                filterChips.forEach(c => c.classList.add('bg-white', 'text-secondary'));

                this.classList.remove('bg-white', 'text-secondary');
                this.classList.add('active', 'bg-dark', 'text-white');

                const filterValue = this.innerText.trim(); // "All", "Plots", "Villas", etc.
                filterData(filterValue);
            });
        });
    }

    function filterData(category) {
        if (category === 'All' || category === 'Fresh on Market') {
            // Optional: Shuffle 'All' so it looks different every time
            const shuffled = [...masterList].sort(() => Math.random() - 0.5);
            renderProperties(shuffled);
            return;
        }

        const filtered = masterList.filter(item => {
            // Normalize Type Strings
            const type = (item.type || "").toLowerCase();
            const title = (item.title || "").toLowerCase();
            const status = (item.status || "").toLowerCase(); // Get status
            const catLower = category.toLowerCase();

            // ADVANCED MATCHING LOGIC
            if (catLower === 'plots') {
                return type.includes('plot') || type.includes('land') || type.includes('residential');
            }
            if (catLower === 'villas') {
                return type.includes('villa') || type.includes('house') || type.includes('kothi') || type.includes('duplex');
            }
            if (catLower === 'apartments' || catLower === 'flats') {
                return type.includes('bhk') || type.includes('flat') || type.includes('apartment') || type.includes('floor');
            }
            if (catLower === 'commercial') {
                return type.includes('office') || type.includes('shop') || type.includes('showroom') || type.includes('booth');
            }
            if (catLower === 'pg') {
                return type.includes('pg') || type.includes('paying guest');
            }
            // SPECIFIC LOGIC FOR NEW LAUNCH
            if (catLower === 'new launch') {
                return status.includes('new') || status.includes('launch') || status.includes('upcoming');
            }

            return type.includes(catLower);
        });

        renderProperties(filtered);
    }

    // 4. HELPER: PRICE FORMATTER
    function formatPrice(price) {
        if (!price) return '<span class="text-muted small">On Request</span>';
        if (String(price).match(/\d/)) {
            if (typeof price === 'number') return "₹ " + price.toLocaleString('en-IN');
            return price;
        }
        return `<span class="text-primary small fw-bold">${price}</span>`;
    }

    // 5. HELPER: BADGE COLOR
    function getBadgeClass(status) {
        const s = (status || "").toLowerCase();
        if (s.includes('new') || s.includes('launch')) return 'bg-primary';
        if (s.includes('sold')) return 'bg-secondary';
        if (s.includes('soon') || s.includes('under')) return 'bg-warning text-dark';
        if (s.includes('rent')) return 'bg-info text-dark';
        return 'bg-success';
    }
    function getMediaHTML(src, title) {

        if (!src) {
            return `<img src="https://via.placeholder.com/400x300?text=Tricity+Rent"
                class="card-img-top"
                style="height:240px; object-fit:cover;">`;
        }

        const ext = src.split('.').pop().toLowerCase();

        if (['mp4', 'webm', 'ogg'].includes(ext)) {
            return `
            <video 
                src="${src}" 
                class="card-img-top"
                style="height:240px; object-fit:cover;"
                muted 
                autoplay 
                loop 
                playsinline>
            </video>
        `;
        }

        return `
        <img 
            src="${src}" 
            class="card-img-top"
            alt="${title}"
            style="height:240px; object-fit:cover;">
    `;
    }
    // 6. RENDER CARDS
    function renderProperties(list) {
        container.innerHTML = '';

        if (list.length === 0) {
            container.innerHTML = `<div class="col-12 text-center py-5"><h3>No properties found.</h3></div>`;
            return;
        }

        list.forEach(prop => {
            const id = prop.id || "unknown";
            let image = "https://via.placeholder.com/400x300?text=Tricity+Rent";
            if (prop.images && prop.images.length > 0) image = prop.images[0];
            else if (prop.image) image = prop.image;

            const priceHtml = formatPrice(prop.price);
            const badgeClass = getBadgeClass(prop.status);
            const city = prop.location?.city || prop.city || "Tricity";

            let specsIcon = "bi-house";
            let specsText = prop.type;
            if (prop.beds) { specsText = `${prop.beds} BHK`; }
            else if (prop.plot_area) { specsIcon = "bi-aspect-ratio"; specsText = prop.plot_area; }
            else if (prop.area) { specsIcon = "bi-arrows-fullscreen"; specsText = prop.area; }

            const html = `
                <div class="col-md-6 col-lg-4 animate-up">
                    <div class="card h-100 shadow-sm border-0 overflow-hidden hover-card">
<div class="position-relative">
    ${getMediaHTML(image, prop.title)}
    <span class="badge ${badgeClass} position-absolute top-0 start-0 m-3 px-3 py-2 rounded-pill shadow-sm">
        ${prop.status || 'Available'}
    </span>                        
                            <span class="badge ${badgeClass} position-absolute top-0 start-0 m-3 px-3 py-2 rounded-pill shadow-sm">
                                ${prop.status || 'Available'}
                            </span>
                            <span class="badge bg-dark bg-opacity-75 position-absolute bottom-0 end-0 m-3">
                                <i class="bi bi-geo-alt-fill"></i> ${city}
                            </span>
                        </div>
                        <div class="card-body">
                            <h5 class="card-title fw-bold text-dark text-truncate mb-1" title="${prop.title}">${prop.title}</h5>
                            <small class="text-secondary d-block mb-3">${prop.location?.sector || ""}</small>
                            <div class="d-flex justify-content-between align-items-center border-top pt-3">
                                <div><h5 class="text-success fw-bold mb-0">${priceHtml}</h5></div>
                                <a href="/property-details.html?id=${id}" class="btn btn-outline-dark btn-sm rounded-pill px-4 fw-bold">View</a>
                            </div>
                        </div>
                        <div class="card-footer bg-light border-0 py-2">
                            <div class="row text-center text-muted small">
                                <div class="col"><i class="bi ${specsIcon} me-1"></i> ${specsText}</div>
                                <div class="col border-start"><i class="bi bi-tag me-1"></i> ${prop.type}</div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML += html;
        });
    }

    init();
});
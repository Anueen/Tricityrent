document.addEventListener('DOMContentLoaded', () => {

    // 1. DATA SOURCES
    const dataSources = [
        '/data/apartments.json',
        '/data/villas.json',
        '/data/plots.json',
        '/data/offices.json',
        '/data/pgdata.json'
    ];

    let masterList = [];
    const container = document.getElementById('property-list-container');
    const filterChips = document.querySelectorAll('.filter-chip');

    // 2. INITIALIZATION
    async function init() {
        try {
            // Load all JSON files
            const promises = dataSources.map(url =>
                fetch(url).then(res => res.ok ? res.json() : null).catch(e => null)
            );
            const results = await Promise.all(promises);

            // Merge data
            results.forEach(fileData => {
                if (fileData) {
                    const items = Array.isArray(fileData) ? fileData : Object.values(fileData);
                    masterList = masterList.concat(items);
                }
            });

            // If no data, use Dummy Data
            if (masterList.length === 0) masterList = generateDummyData();

            // Render "All" properties initially
            renderProperties(masterList);

        } catch (error) {
            console.error("Error:", error);
            renderProperties(generateDummyData());
        }
    }

    // 3. FILTER CLICK LOGIC
    filterChips.forEach(chip => {
        chip.addEventListener('click', function () {
            // Remove 'active' class from all
            filterChips.forEach(c => c.classList.remove('active'));
            // Add 'active' class to clicked
            this.classList.add('active');

            const category = this.innerText.trim();
            filterData(category);
        });
    });

    function filterData(category) {
        if (category === 'All') {
            renderProperties(masterList);
            return;
        }

        const filtered = masterList.filter(item => {
            const type = (item.type || "").toLowerCase();
            const status = (item.status || "").toLowerCase();
            const catLower = category.toLowerCase();

            // Matching Logic
            if (catLower === 'plots') return type.includes('plot');
            if (catLower === 'villas') return type.includes('villa') || type.includes('kothi');
            if (catLower === 'apartments') return type.includes('apartment') || type.includes('flat');
            if (catLower === 'commercial') return type.includes('office') || type.includes('shop');
            if (catLower === 'new launch') return status.includes('new') || status.includes('launch');
            
            return type.includes(catLower);
        });

        renderProperties(filtered);
    }

    // 4. PRICE FORMATTER (Hides Price for Specific Types)
    function formatPrice(price, type, status) {
        const t = (type || "").toLowerCase();
        const s = (status || "").toLowerCase();

        // HIDE PRICE IF: Villa, Office, Commercial, Rent
        if (t.includes('villa') || t.includes('kothi') || t.includes('office') || 
            t.includes('commercial') || s.includes('rent')) {
            return `<span class="badge bg-light text-success border border-success px-2 py-1">Price on Request</span>`;
        }

        // Show Price for Plots/Flats
        if (!price) return `<span class="badge bg-light text-success border border-success px-2 py-1">Price on Request</span>`;
        
        let formatted = price;
        if (typeof price === 'number') {
            if (price >= 10000000) formatted = (price / 10000000).toFixed(2) + " Cr";
            else if (price >= 100000) formatted = (price / 100000).toFixed(2) + " L";
            else formatted = price.toLocaleString('en-IN');
        }
        return `<span class="fw-bold text-dark fs-5">₹ ${formatted}</span>`;
    }

    // 5. RENDER CARDS
    function renderProperties(list) {
        container.innerHTML = '';

        if(list.length === 0) {
            container.innerHTML = `<div class="col-12 text-center py-5 text-muted">No properties found.</div>`;
            return;
        }

        list.forEach(prop => {
            const id = prop.id || "prop" + Math.random().toString(36).substr(2, 5);
            
            // Image Logic
            let img = "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=600";
            if(prop.images && prop.images.length > 0) img = prop.images[0];
            else if(prop.image) img = prop.image;

            // Price HTML
            const priceDisplay = formatPrice(prop.price, prop.type, prop.status);
            
            const html = `
            <div class="col-md-6 col-lg-4 animate-up">
                <div class="card h-100 border-0 shadow-sm rounded-4 overflow-hidden listing-card">
                    <div class="position-relative">
                        <img src="${img}" class="card-img-top" style="height: 240px; object-fit: cover;" alt="${prop.title}" loading="lazy">
                        <span class="badge bg-success position-absolute top-0 start-0 m-3 px-3 py-2 rounded-pill shadow-sm">
                            ${prop.status || 'Available'}
                        </span>
                        <span class="badge bg-dark bg-opacity-75 position-absolute bottom-0 end-0 m-3 rounded-pill">
                            <i class="bi bi-geo-alt-fill text-warning"></i> ${prop.city || 'Tricity'}
                        </span>
                    </div>
                    <div class="card-body p-4">
                        <h5 class="fw-bold text-truncate" title="${prop.title}">${prop.title}</h5>
                        <p class="text-secondary small mb-3">
                            <i class="bi bi-tag-fill me-1"></i> ${prop.type}
                        </p>
                        <div class="d-flex justify-content-between align-items-center border-top pt-3">
                            <div>${priceDisplay}</div>
                            <a href="/property-details.html?id=${id}" class="btn btn-sm btn-outline-success rounded-pill px-4 fw-bold">View</a>
                        </div>
                    </div>
                </div>
            </div>`;
            container.insertAdjacentHTML('beforeend', html);
        });
    }

    // Dummy Data Generator
    function generateDummyData() {
        return [
            { id: "1", title: "Luxury Villa", type: "Villa", price: 0, status: "New Launch", city: "Mohali" },
            { id: "2", title: "IT City Plot", type: "Residential Plot", price: 8500000, status: "Resale", city: "Mohali" },
            { id: "3", title: "Office Space", type: "Commercial Office", price: 0, status: "Rent", city: "Chandigarh" }
        ];
    }

    init();
});
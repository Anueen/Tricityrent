

window.addEventListener('scroll', function () {
    const navbar = document.getElementById('mainNavbar');

    if (window.scrollY > 10) {
        navbar.classList.add('shadow-sm');
    } else {
        navbar.classList.remove('shadow-sm');
    }
});


document.addEventListener("scroll", function () {
    const bottomNav = document.getElementById("mobileBottomNav");
    const footer = document.querySelector("footer");

    if (!bottomNav || !footer) return;

    const footerRect = footer.getBoundingClientRect();
    const windowHeight = window.innerHeight;

    if (footerRect.top < windowHeight - 50) {
        bottomNav.classList.add("nav-hidden");
    } else {
        bottomNav.classList.remove("nav-hidden");
    }
});
/* assets/js/main.js */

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

            // SHUFFLE: Randomize the "All" view so it looks professional (mixed property types)
            masterList.sort(() => Math.random() - 0.5);

            // Initial Render
            renderProperties(masterList);

        } catch (error) {
            console.error("Data Load Error:", error);
            container.innerHTML = `<div class="col-12 text-center text-danger">Failed to load properties.</div>`;
        }
    }

    // 3. FILTER LOGIC (Clicking Chips)
    if (filterChips) {
        filterChips.forEach(chip => {
            chip.addEventListener('click', function() {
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
            renderProperties(masterList);
            return;
        }

        const filtered = masterList.filter(item => {
            // Normalize Type Strings
            const type = (item.type || "").toLowerCase();
            const title = (item.title || "").toLowerCase();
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
            if (catLower === 'new launch') {
                return (item.status || "").toLowerCase().includes('new') || (item.status || "").toLowerCase().includes('launch');
            }

            return type.includes(catLower);
        });

        renderProperties(filtered);
    }

    // 4. HELPER: PRICE FORMATTER
    function formatPrice(price) {
        if (!price) return '<span class="text-muted small">On Request</span>';
        
        // Check if string contains numbers (e.g. "₹65,00,000" or "1.25 Cr")
        if (String(price).match(/\d/)) {
            // If it's just a raw number, format it
            if (typeof price === 'number') return "₹ " + price.toLocaleString('en-IN');
            return price; // Return formatted string as is (e.g. "₹1.25 Cr")
        }
        
        // Fallback for "Call for Price"
        return `<span class="text-primary small fw-bold">${price}</span>`;
    }

    // 5. HELPER: BADGE COLOR
    function getBadgeClass(status) {
        const s = (status || "").toLowerCase();
        if (s.includes('new') || s.includes('launch')) return 'bg-primary'; // Blue
        if (s.includes('sold')) return 'bg-secondary'; // Gray
        if (s.includes('soon') || s.includes('under')) return 'bg-warning text-dark'; // Yellow
        if (s.includes('rent')) return 'bg-info text-dark'; // Cyan
        return 'bg-success'; // Green (Available)
    }

    // 6. RENDER CARDS
    function renderProperties(list) {
        container.innerHTML = '';

        if (list.length === 0) {
            container.innerHTML = `<div class="col-12 text-center py-5"><h3>No properties found.</h3></div>`;
            return;
        }

        // Limit to 9 items for "Latest Properties" to keep it fast (Optional)
        // const displayList = list.slice(0, 9); 
        const displayList = list; 

        displayList.forEach(prop => {
            const id = prop.id || "unknown";
            
            // Image Fallback
            let image = "https://via.placeholder.com/400x300?text=Tricity+Rent";
            if (prop.images && prop.images.length > 0) image = prop.images[0];
            else if (prop.image) image = prop.image;

            const priceHtml = formatPrice(prop.price);
            const badgeClass = getBadgeClass(prop.status);
            const city = prop.location?.city || prop.city || "Tricity";
            
            // Specs Logic (Show Area if Plot, BHK if House)
            let specsIcon = "bi-house";
            let specsText = prop.type;
            if (prop.beds) { specsText = `${prop.beds} BHK`; }
            else if (prop.plot_area) { specsIcon = "bi-aspect-ratio"; specsText = prop.plot_area; }
            else if (prop.area) { specsIcon = "bi-arrows-fullscreen"; specsText = prop.area; }

            const html = `
                <div class="col-md-6 col-lg-4 animate-up">
                    <div class="card h-100 shadow-sm border-0 overflow-hidden hover-card">
                        
                        <div class="position-relative">
                            <img src="${image}" class="card-img-top" alt="${prop.title}" style="height: 240px; object-fit: cover;">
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
                                <div>
                                    <h5 class="text-success fw-bold mb-0">${priceHtml}</h5>
                                </div>
                                <a href="/property-details.html?id=${id}" class="btn btn-outline-dark btn-sm rounded-pill px-4 fw-bold">View</a>
                            </div>
                        </div>

                        <div class="card-footer bg-light border-0 py-2">
                            <div class="row text-center text-muted small">
                                <div class="col">
                                    <i class="bi ${specsIcon} me-1"></i> ${specsText}
                                </div>
                                <div class="col border-start">
                                    <i class="bi bi-tag me-1"></i> ${prop.type}
                                </div>
                            </div>
                        </div>

                    </div>
                </div>
            `;
            container.innerHTML += html;
        });
    }

    // Start
    init();
});
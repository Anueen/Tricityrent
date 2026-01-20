// assets/js/main.js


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

/* =========================================
   UPDATED ASSETS/JS/MAIN.JS
   ========================================= */
document.addEventListener('DOMContentLoaded', () => {

    // 1. DEFINITION: List all your JSON file paths here
    // Note: Use forward slashes (/) for web paths, not backslashes (\)
    const dataSources = [
        '/data/apartments.json',
        '/data/offices.json',
        '/data/pgdata.json',
        '/data/plots.json',
        '/data/properties.json', // Assuming this is general properties
        '/data/villas.json'
    ];

    // Master array to hold ALL data combined
    let masterPropertyList = [];

    // DOM Elements
    const container = document.getElementById('property-list-container');
    const citySelect = document.getElementById('citySelect');
    const searchBtn = document.getElementById('btnSearch');

    // =========================================================
    // 2. FETCH & MERGE: Load all files simultaneously
    // =========================================================
    async function loadAllProperties() {
        try {
            // Create an array of fetch promises
            const fetchPromises = dataSources.map(url =>
                fetch(url)
                    .then(response => {
                        if (!response.ok) throw new Error(`Failed to load ${url}`);
                        return response.json();
                    })
                    .catch(err => {
                        console.error("Error loading file:", err);
                        return []; // Return empty array if a file fails so others still load
                    })
            );

            // Wait for all to finish
            const results = await Promise.all(fetchPromises);

            // Merge array of arrays into one single flat array
            // We also add a 'sourceType' tag just in case we need it later
            masterPropertyList = results.flat().map(item => ({
                ...item,
                // Ensure city is normalized (trim spaces, proper case)
                city: item.city ? item.city.trim() : "Unknown"
            }));

            console.log(`Loaded ${masterPropertyList.length} total properties.`);

            // Initial Render (Show All)
            renderProperties(masterPropertyList);

        } catch (error) {
            console.error("Critical Error:", error);
            container.innerHTML = `<p class="text-center text-danger">Failed to load property data.</p>`;
        }
    }

    // =========================================================
    // 3. RENDER: Generate HTML for the cards
    // =========================================================
    function renderProperties(properties) {
        container.innerHTML = ''; // Clear existing content

        if (properties.length === 0) {
            container.innerHTML = `
                <div class="col-12 text-center py-5">
                    <h3>No properties found.</h3>
                    <p class="text-muted">Try changing your search filters.</p>
                </div>`;
            return;
        }

        properties.forEach(prop => {
            // Handle different image fields (some JSONs might use 'image', others 'img')
            const imageSrc = prop.image || prop.img || prop.thumbnail || 'https://via.placeholder.com/400x300?text=No+Image';

            // Handle Price Formatting
            const priceDisplay = prop.price ? `₹${prop.price}` : 'Price on Request';

            // Create Card HTML
            const cardHTML = `
                <div class="col-md-6 col-lg-4 fade-in">
                    <div class="card h-100 shadow-sm border-0 overflow-hidden">
                        <div class="position-relative">
                            <img src="${imageSrc}" class="card-img-top" alt="${prop.title || 'Property'}" style="height: 250px; object-fit: cover;">
                            <span class="badge bg-success position-absolute top-0 start-0 m-3">
                                ${prop.type || 'Property'}
                            </span>
                            <span class="badge bg-dark position-absolute bottom-0 start-0 m-3">
                                <i class="bi bi-geo-alt-fill"></i> ${prop.city}
                            </span>
                        </div>
                        <div class="card-body">
                            <h5 class="card-title fw-bold text-dark text-truncate">${prop.title || 'Untitled Property'}</h5>
                            <p class="card-text text-muted small text-truncate">
                                ${prop.location || prop.address || prop.city}
                            </p>
                            <div class="d-flex justify-content-between align-items-center mt-3">
                                <h5 class="text-success mb-0 fw-bold">${priceDisplay}</h5>
                                <a href="#" class="btn btn-outline-success btn-sm rounded-pill">Details</a>
                            </div>
                        </div>
                        <div class="card-footer bg-white border-top-0 py-3">
                            <div class="row text-center small text-secondary">
                                <div class="col">
                                    <i class="bi bi-arrows-fullscreen"></i> ${prop.area || 'N/A'}
                                </div>
                                <div class="col">
                                    <i class="bi bi-house"></i> ${prop.bhk ? prop.bhk + ' BHK' : 'N/A'}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML += cardHTML;
        });
    }

    // =========================================================
    // 4. FILTER: The Logic to handle "Mohali"
    // =========================================================
    function filterData() {
        const selectedCity = citySelect.value; // e.g., "Mohali", "all"

        console.log("Filtering for:", selectedCity);

        const filteredList = masterPropertyList.filter(item => {
            // 1. If "all" is selected, return everything
            if (selectedCity === 'all') return true;

            // 2. Normalize data for comparison (case-insensitive)
            const dataCity = (item.city || '').toLowerCase();
            const filterCity = selectedCity.toLowerCase();

            // 3. Strict check
            return dataCity === filterCity;
        });

        renderProperties(filteredList);
    }

    // =========================================================
    // 5. EVENTS: Trigger filters
    // =========================================================

    // Filter when the "Search" button is clicked
    if (searchBtn) {
        searchBtn.addEventListener('click', (e) => {
            e.preventDefault(); // Stop form submission refresh
            filterData();
        });
    }

    // Optional: Filter immediately when dropdown changes
    if (citySelect) {
        citySelect.addEventListener('change', filterData);
    }

    // Initialize
    loadAllProperties();
});
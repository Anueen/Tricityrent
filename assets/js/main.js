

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
document.addEventListener('DOMContentLoaded', () => {

    const dataSources = [
        '/data/apartments.json',
        '/data/offices.json',
        '/data/pgdata.json',
        '/data/plots.json',
        '/data/villas.json'
    ];

    let masterPropertyList = [];

    const container = document.getElementById('property-list-container');
    const citySelect = document.getElementById('citySelect');
    const searchBtn = document.getElementById('btnSearch');

    async function loadAllProperties() {
        try {
            const fetchPromises = dataSources.map(url =>
                fetch(url)
                    .then(res => {
                        if (!res.ok) throw new Error(`Status ${res.status}`);
                        return res.json();
                    })
                    .catch(err => {
                        console.error(`Error loading ${url}:`, err);
                        return null;
                    })
            );

            const results = await Promise.all(fetchPromises);

            masterPropertyList = [];

            results.forEach(fileData => {
                if (!fileData) return;

                const dataArray = Array.isArray(fileData) ? fileData : Object.values(fileData);

                const cleanItems = dataArray.map(item => {

                    let finalCity = "Unknown";
                    if (item.location && item.location.city) {
                        finalCity = item.location.city;
                    } else if (item.city) {
                        finalCity = item.city;
                    }

                    let finalImage = "https://via.placeholder.com/400x300?text=No+Image";
                    if (Array.isArray(item.images) && item.images.length > 0) {
                        finalImage = item.images[0];
                    } else if (item.image) {
                        finalImage = item.image;
                    }

                    let finalPrice = "On Request";
                    if (typeof item.price === 'number') {
                        finalPrice = "₹" + item.price.toLocaleString('en-IN');
                    } else if (item.price) {
                        finalPrice = item.price;
                    }

                    let finalSpecs = "";
                    if (item.type) finalSpecs = item.type;
                    if (item.beds) finalSpecs = item.beds + " BHK";

                    let finalArea = item.area || item.plot_area || "N/A";

                    return {
                        title: item.title,
                        city: finalCity.trim(),
                        type: item.type || item.category || "Property",
                        price: finalPrice,
                        image: finalImage,
                        specs: finalSpecs,
                        area: finalArea,
                        id: item.id
                    };
                });

                masterPropertyList = masterPropertyList.concat(cleanItems);
            });

            console.log(`Successfully loaded ${masterPropertyList.length} items.`);
            renderProperties(masterPropertyList);

        } catch (error) {
            console.error("Critical Error:", error);
        }
    }

    function renderProperties(properties) {
        container.innerHTML = '';

        if (properties.length === 0) {
            container.innerHTML = `<h3 class="text-center w-100 mt-5">No properties found.</h3>`;
            return;
        }

        properties.forEach(prop => {
            // FIX: Ensure ID is valid, fallback if missing
            const propertyId = prop.id || 'unknown';

            const safeId = String(prop.id).trim(); 

            const cardHTML = `
                <div class="col-md-6 col-lg-4">
                    <div class="card h-100 shadow-sm border-0 overflow-hidden">
                        <div class="position-relative">
                            <img src="${prop.image}" class="card-img-top" alt="${prop.title}" style="height: 250px; object-fit: cover;">
                            <span class="badge bg-success position-absolute top-0 start-0 m-3">${prop.type}</span>
                            <span class="badge bg-dark position-absolute bottom-0 start-0 m-3">
                                <i class="bi bi-geo-alt-fill"></i> ${prop.city}
                            </span>
                        </div>
                        <div class="card-body">
                            <h5 class="card-title fw-bold text-dark text-truncate">${prop.title}</h5>
                            <div class="d-flex justify-content-between align-items-center mt-3">
                                <h5 class="text-success mb-0 fw-bold">${prop.price}</h5>
                                
                                <!-- !!! CHANGE IS HERE: Clean URL Format !!! -->
                                <a href="/property-details/${safeId}" class="btn btn-outline-success btn-sm rounded-pill">Details</a>
                                
                            </div>
                        </div>
                        <div class="card-footer bg-white border-top-0 py-3">
                            <div class="row text-center small text-secondary">
                                <div class="col"><i class="bi bi-arrows-fullscreen"></i> ${prop.area}</div>
                                <div class="col"><i class="bi bi-house"></i> ${prop.specs}</div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML += cardHTML;
        });
    }


    function filterData() {
        const selectedCity = citySelect ? citySelect.value : 'all';
        const typeSelect = document.getElementById('typeSelect');
        const selectedType = typeSelect ? typeSelect.value : 'all';

        console.log(`Filtering: City=${selectedCity} | Type=${selectedType}`);

        const filteredList = masterPropertyList.filter(item => {

            let matchesCity = true;
            if (selectedCity !== 'all') {
                matchesCity = item.city.toLowerCase() === selectedCity.toLowerCase();
            }

            let matchesType = true;
            if (selectedType !== 'all') {
                const itemType = (item.type || '').toLowerCase();

                if (selectedType === 'plot') {
                    matchesType = itemType.includes('plot') || itemType.includes('residential');
                }
                else if (selectedType === 'villa') {
                    matchesType = itemType.includes('villa') || itemType.includes('kothi');
                }
                else if (selectedType === 'commercial') {
                    matchesType = itemType.includes('office') || itemType.includes('commercial') || itemType.includes('shop');
                }
                else if (selectedType === 'apartment') {
                    matchesType = itemType.includes('bhk') || itemType.includes('flat') || itemType.includes('apartment');
                }
                else if (selectedType === 'pg') {
                    matchesType = itemType.includes('pg') || itemType.includes('paying guest');
                }
            }

            return matchesCity && matchesType;
        });

        renderProperties(filteredList);
    }

    if (searchBtn) {
        searchBtn.addEventListener('click', (e) => {
            e.preventDefault();
            filterData();
        });
    }

    if (citySelect) citySelect.addEventListener('change', filterData);

    const typeSelect = document.getElementById('typeSelect');
    if (typeSelect) typeSelect.addEventListener('change', filterData);

    loadAllProperties();
});
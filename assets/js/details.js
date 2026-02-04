document.addEventListener('DOMContentLoaded', async () => {

    // 1. GET ID FROM URL
    // Supports both: /property-details/MH0001 AND /property-details.html?id=MH0001
    let propertyId = null;
    
    // Check path (example.com/property-details/MH0001)
    const pathSegments = window.location.pathname.split('/');
    const lastSegment = pathSegments[pathSegments.length - 1];
    
    if (lastSegment && lastSegment !== 'property-details.html') {
        propertyId = lastSegment;
    } 
    // Fallback for Localhost/Live Server (?id=MH0001)
    else {
        const urlParams = new URLSearchParams(window.location.search);
        propertyId = urlParams.get('id');
    }

    if (!propertyId) {
        alert("No Property ID Found!");
        window.location.href = '/'; // Go Home
        return;
    }

    // 2. FETCH DATA (Same sources as main.js)
    const dataSources = [
        '/data/apartments.json',
        '/data/offices.json',
        '/data/pgdata.json',
        '/data/plots.json',
        '/data/villas.json',
        '/data/properties.json'
    ];

    try {
        const fetchPromises = dataSources.map(url => fetch(url).then(res => res.ok ? res.json() : null));
        const allFiles = await Promise.all(fetchPromises);

        // 3. FIND THE MATCHING PROPERTY
        let foundProperty = null;

        for (const fileData of allFiles) {
            if (!fileData) continue;
            const list = Array.isArray(fileData) ? fileData : Object.values(fileData);
            
            // Compare IDs (Using == to allow string '1' to match number 1)
            foundProperty = list.find(item => item.id == propertyId);
            
            if (foundProperty) break; // Stop looking if found
        }

        // 4. RENDER TO HTML
        if (foundProperty) {
            // Normalizing Data (Handling missing fields)
            const p = foundProperty;
            const price = typeof p.price === 'number' ? "₹" + p.price.toLocaleString('en-IN') : (p.price || "On Request");
            const image = (p.images && p.images[0]) ? p.images[0] : (p.image || "https://via.placeholder.com/800x600");
            const city = p.location?.city || p.city || "Tricity";
            
            let specs = p.type;
            if(p.beds) specs = `${p.beds} BHK`;

            // Inject into DOM
            document.getElementById('detail-title').textContent = p.title;
            document.getElementById('detail-price').textContent = price;
            document.getElementById('detail-image').src = image;
            document.getElementById('detail-city').textContent = city;
            document.getElementById('detail-type').textContent = p.type || "Property";
            document.getElementById('detail-area').textContent = p.area || p.plot_area || "N/A";
            document.getElementById('detail-specs').textContent = specs;
            document.getElementById('detail-id').textContent = p.id;

            // Show Content
            document.getElementById('loading-spinner').classList.add('d-none');
            document.getElementById('property-content').classList.remove('d-none');
        } else {
            document.getElementById('loading-spinner').innerHTML = '<h3 class="text-danger">Property Not Found</h3>';
        }

    } catch (error) {
        console.error("Error:", error);
    }
});
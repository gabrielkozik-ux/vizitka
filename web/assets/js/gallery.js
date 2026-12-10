// Galerie v reportazich: vykresli jen nahledy (bez zvetsovani po kliknuti).
// Lightbox je zruseny zamerne: zvetsena fotka se orezavala a autor fotek
// (Jirka Urban) si nepreje orezy. Fotky se zobrazuji cele v mrizce.
document.addEventListener('DOMContentLoaded', function () {
    const gallery = document.getElementById('gallery');
    if (!gallery) return;

    const totalImages = parseInt(gallery.getAttribute('data-count'), 10) || 0;
    const imagePath = gallery.getAttribute('data-path');
    const altPrefix = gallery.getAttribute('data-alt-prefix') || 'Fotografie z galerie';

    for (let i = 1; i <= totalImages; i++) {
        const img = document.createElement('img');
        img.src = `${imagePath}${i}.jpg`; // nazvy 1.jpg, 2.jpg, ...
        img.alt = `${altPrefix} ${i}`;
        img.loading = 'lazy';
        // Pojistka: kdyz soubor chybi (spatne data-count), nahled se nezobrazi
        img.addEventListener('error', function () { img.remove(); });
        gallery.appendChild(img);
    }
});

// Se ejecuta síncronamente para evitar el "defer" de Odoo.

(function() {
    // 1. Gestión de GIFs Aleatorios
    const totalGifs = 8;
    const randomNum = Math.floor(Math.random() * totalGifs) + 1;
    // const gifElement = document.getElementById('random_donation_gif');
    // if (gifElement) {
    //     gifElement.src = `/website_donation/static/src/img/gifs/${randomNum}.gif`;
    // }

    const gifElement = document.getElementById('random_donation_gif');
    
    if (gifElement) {
        // Asignamos la ruta
        gifElement.src = `/website_donation/static/src/img/gifs/${randomNum}.gif`;
        
        // REVELACIÓN: Esperamos un suspiro (o al evento load) para mostrarlo
        gifElement.onload = function() {
            gifElement.classList.add('gif-loaded');
        };
        
        // Por si el cache es muy rápido y el onload no dispara
        if (gifElement.complete) {
            gifElement.classList.add('gif-loaded');
        }
    }
    
    // 2. Configuración de Fuegos Artificiales y PERSONALIZACIÓN
    var duration = 4000; // 3.5 segundos
    var animationEnd = Date.now() + duration;
    
    // AQUÍ ESTÁN TUS PARÁMETROS DE PERSONALIZACIÓN
    var defaults = { 
        startVelocity: 30, 
        spread: 360, 
        ticks: 60, 
        zIndex: 999999,
        // --- PERSONALIZACIÓN VISUAL ---
        colors: ['#28a745', '#ffffff', '#ffc107', '#17a2b8', '#e83e8c'], // Tus colores corporativos
        shapes: ['square'], // Puedes usar 'circle', 'square' (y 'star' en versiones recientes)
        scalar: 1.3 // Tamaño de las partículas: 1 es normal, 2 es doble, 0.5 es la mitad.
    };

    function randomInRange(min, max) {
        return Math.random() * (max - min) + min;
    }

    // 3. El Bucle de Disparos
    var interval = setInterval(function() {
        var timeLeft = animationEnd - Date.now();

        if (timeLeft === 0 || Date.now() >= animationEnd) {
            return clearInterval(interval);
        }

        var particleCount = 50 * (timeLeft / duration);
        
        // Disparo Izquierdo
        window.confetti(Object.assign({}, defaults, { 
            particleCount: particleCount,
            origin: { x: randomInRange(0.1, 0.3), y: Math.random() - 0.2 }
        }));
        
        // Disparo Derecho
        window.confetti(Object.assign({}, defaults, { 
            particleCount: particleCount,
            origin: { x: randomInRange(0.7, 0.9), y: Math.random() - 0.2 }
        }));
    }, 250);

    // 4. Cronómetro absoluto para desvanecer
    setTimeout(function() {
        const splash = document.getElementById('donation_splash_screen');
        if (splash) {
            splash.classList.add('splash-hidden');
            setTimeout(function() { splash.remove(); }, 1000);
        }
    }, 4000);
})();
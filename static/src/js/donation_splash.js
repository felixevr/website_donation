/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.DonationSplashWidget = publicWidget.Widget.extend({
    selector: '#donation_splash_screen', // El widget solo se activa si este div existe en la página

    start: function () {
        this._triggerConfetti();
        return this._super.apply(this, arguments);
    },

    _triggerConfetti: function () {
        // Verificamos que la librería externa haya cargado
        if (typeof confetti !== 'undefined') {
            const duration = 3 * 1000;
            const animationEnd = Date.now() + duration;
            const defaults = { startVelocity: 30, spread: 360, ticks: 60, zIndex: 10000 };

            const interval = setInterval(function() {
                const timeLeft = animationEnd - Date.now();
                if (timeLeft <= 0) { 
                    return clearInterval(interval); 
                }
                const particleCount = 50 * (timeLeft / duration);
                confetti(Object.assign({}, defaults, { 
                    particleCount, 
                    origin: { x: Math.random(), y: Math.random() - 0.2 } 
                }));
            }, 250);
        } else {
            console.warn("La librería de confetti no se cargó correctamente.");
        }
    }
});


import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.DonationSplash = publicWidget.Widget.extend({
    selector: '#donation_splash_screen',

    start: function () {
        // 1. LÓGICA DE GIFS (Secuencial y DRY)
        // Solo cambia este número si agregas más GIFs en tu carpeta
        const totalGifs = 8; 
        const randomNum = Math.floor(Math.random() * totalGifs) + 1;
        const gifUrl = `/website_donation/static/src/img/gifs/${randomNum}.gif`;
        
        // Inyectamos la ruta en la imagen
        this.$('#random_donation_gif').attr('src', gifUrl);

        // 2. DISPARO INMEDIATO DEL CONFETTI (Efecto Explosión Clásica)
        // Como la librería está en el manifest local, ya no hay retrasos de descarga.
        this._fireClassicConfetti();

        // 3. CRONÓMETRO PRECISO PARA EL DESVANECIMIENTO
        setTimeout(() => {
            this.$el.addClass('splash-hidden');
            
            // Eliminamos el div para que el usuario pueda hacer clic en la factura
            setTimeout(() => {
                this.$el.remove();
            }, 1000); // 1s es el tiempo que dura la transición CSS
        }, 4000);

        return this._super.apply(this, arguments);
    },

    _fireClassicConfetti: function () {
        // Esta es la configuración original de explosión central que viste en tu primera prueba
        window.confetti({
            particleCount: 150, // Gran cantidad de partículas de golpe
            spread: 80,         // Qué tan ancho es el radio de explosión
            origin: { y: 0.6 }, // Desde qué altura sale (ligeramente más abajo del centro)
            zIndex: 999999      // Aseguramos que esté por encima de TODO
        });
    }
});
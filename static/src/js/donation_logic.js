/** @odoo-module **/

// import publicWidget from "@web/legacy/js/public/public_widget";

// publicWidget.registry.DonationCausesWidget = publicWidget.Widget.extend({
//     // 1. El Selector: Odoo buscará este elemento en el DOM. 
//     // Si no lo encuentra, el widget no se inicia (ahorrando memoria).
//     selector: '.s_donation_form', // Asegúrate de que tu formulario o contenedor tenga esta clase

//     // 2. Eventos: Mapeo declarativo (Evento -> Elemento -> Función)
//     events: {
//         'change .fhp-master-checkbox': '_onMasterCheckboxChange',
//     },

//     /**
//      * @override
//      */
//     start: function () {
//         // start() se ejecuta justo cuando el widget se ancla al DOM.
//         // Es un buen lugar para inicializar cosas si fuera necesario.
//         return this._super.apply(this, arguments);
//     },

//     // 3. La Lógica
//     _onMasterCheckboxChange: function (ev) {
//         // Verificamos si el checkbox maestro fue marcado o desmarcado
//         const isChecked = ev.currentTarget.checked;
        
//         // Buscamos todos los demás checkboxes de misiones dentro de nuestro contenedor
//         // y les aplicamos el mismo estado
//         const childCheckboxes = this.el.querySelectorAll('.mission-checkbox');
//         childCheckboxes.forEach(checkbox => {
//             checkbox.checked = isChecked;
//         });
//     }
// });



import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.DonationCausesWidget = publicWidget.Widget.extend({
    selector: '.s_donation_form',

    // Ahora escuchamos los cambios en AMBOS tipos de checkboxes
    events: {
        'change .fhp-master-checkbox': '_onMasterCheckboxChange',
        'change .mission-checkbox': '_onChildCheckboxChange',
    },

    start: function () {
        // Guardamos referencias a los elementos al iniciar para no buscarlos cada vez
        this.masterCheckbox = this.el.querySelector('.fhp-master-checkbox');
        // Convertimos el NodeList a un Array de JS para poder usar funciones avanzadas
        this.childCheckboxes = Array.from(this.el.querySelectorAll('.mission-checkbox'));
        this.submitButton = this.el.querySelector('#btn_submit_donation');
        
        // El JS ya está listo, quitamos el candado a todos los checkboxes
        const allCheckboxes = this.el.querySelectorAll('input[type="checkbox"]');
        allCheckboxes.forEach(cb => cb.disabled = false);

        // Evaluamos el estado inicial del botón al cargar la página
        this._updateButtonState();
        
        return this._super.apply(this, arguments);
    },

    _onMasterCheckboxChange: function (ev) {
        const isChecked = ev.currentTarget.checked;
        // Si el maestro cambia, todos los hijos copian su estado
        this.childCheckboxes.forEach(cb => cb.checked = isChecked);
        this._updateButtonState();
    },

    _onChildCheckboxChange: function (ev) {
        // .every() verifica si TODOS los hijos están marcados
        const allChecked = this.childCheckboxes.every(cb => cb.checked);
        // Ajustamos el maestro dependiendo de si todos los hijos lo están
        this.masterCheckbox.checked = allChecked;
        this._updateButtonState();
    },

    _updateButtonState: function () {
        // .some() verifica si AL MENOS UNO está marcado
        const anyChecked = this.masterCheckbox.checked || this.childCheckboxes.some(cb => cb.checked);
        
        // Si no hay ninguno chequeado, el botón se deshabilita
        this.submitButton.disabled = !anyChecked;
    }
});


//  WIDGET PARA LA PÁGINA DE CHECKOUT
publicWidget.registry.DonationCheckoutWidget = publicWidget.Widget.extend({
    // Este widget solo despertará cuando vea un elemento con esta clase (Página 2)
    selector: '.s_donation_checkout',

    events: {
        // Escuchamos clics en los botones de montos predefinidos
        'click .preset-amount': '_onPresetAmountClick',
        // Escuchamos cuando el usuario escribe a mano en el input principal
        'input .custom-amount-input': '_onCustomAmountInput',
    },

    start: function () {
        // Guardamos referencias para no buscarlas en cada clic
        this.amountInput = this.el.querySelector('.custom-amount-input');
        this.presetButtons = Array.from(this.el.querySelectorAll('.preset-amount'));
        
        return this._super.apply(this, arguments);
    },

    _onPresetAmountClick: function (ev) {
        // 1. Apagamos todos los botones quitándoles la clase 'active'
        this.presetButtons.forEach(btn => btn.classList.remove('active'));
        
        // 2. Encendemos solo el botón que fue presionado
        const clickedButton = ev.currentTarget;
        clickedButton.classList.add('active');
        
        // 3. Leemos el valor guardado en el atributo 'data-amount' (ej. 50)
        const amountValue = clickedButton.dataset.amount;
        
        // 4. Inyectamos ese valor en el input principal de texto
        this.amountInput.value = amountValue;
    },

    _onCustomAmountInput: function (ev) {
        // Si el usuario empieza a escribir manualmente, apagamos todos los botones
        // porque ya no está usando las opciones predefinidas.
        this.presetButtons.forEach(btn => btn.classList.remove('active'));
    }
});
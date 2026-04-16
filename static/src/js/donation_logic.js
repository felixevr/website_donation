/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.DonationCausesWidget = publicWidget.Widget.extend({
    selector: '.s_donation_form',

    events: {
        'change .fhp-master-checkbox': '_onMasterCheckboxChange',
        'change .mission-checkbox': '_onChildCheckboxChange',
    },

    start: function () {
        // Cache DOM elements
        this.masterCheckbox = this.el.querySelector('.fhp-master-checkbox');
        this.childCheckboxes = Array.from(
            this.el.querySelectorAll('.mission-checkbox')
        );
        this.submitButton = this.el.querySelector('#btn_submit_donation');
        
        // Enable all checkboxes once JS is fully loaded
        const allCheckboxes = this.el.querySelectorAll(
            'input[type="checkbox"]'
        );
        allCheckboxes.forEach(cb => cb.disabled = false);

        this._updateButtonState();
        
        return this._super.apply(this, arguments);
    },

    _onMasterCheckboxChange: function (ev) {
        const isChecked = ev.currentTarget.checked;
        // Sync child checkboxes with master state
        this.childCheckboxes.forEach(cb => cb.checked = isChecked);
        this._updateButtonState();
    },

    _onChildCheckboxChange: function (ev) {
        // Update master checkbox if all children are checked
        const allChecked = this.childCheckboxes.every(cb => cb.checked);
        this.masterCheckbox.checked = allChecked;
        this._updateButtonState();
    },

    _updateButtonState: function () {
        // Enable submit button if at least one option is selected
        const anyChecked = this.masterCheckbox.checked || 
                           this.childCheckboxes.some(cb => cb.checked);
        
        this.submitButton.disabled = !anyChecked;
    }
});

publicWidget.registry.DonationCheckoutWidget = publicWidget.Widget.extend({
    selector: '.s_donation_checkout',

    events: {
        'click .preset-amount': '_onPresetAmountClick',
        'input .custom-amount-input': '_onCustomAmountInput',
    },

    start: function () {
        // Cache DOM elements
        this.amountInput = this.el.querySelector('.custom-amount-input');
        this.presetButtons = Array.from(
            this.el.querySelectorAll('.preset-amount')
        );
        
        return this._super.apply(this, arguments);
    },

    _onPresetAmountClick: function (ev) {
        // Clear active state from all preset buttons
        this.presetButtons.forEach(btn => btn.classList.remove('active'));
        
        // Set clicked button as active
        const clickedButton = ev.currentTarget;
        clickedButton.classList.add('active');
        
        // Update main input with the preset amount
        this.amountInput.value = clickedButton.dataset.amount;
    },

    _onCustomAmountInput: function (ev) {
        // Remove active state from presets when user types a custom amount
        this.presetButtons.forEach(btn => btn.classList.remove('active'));
    }
});
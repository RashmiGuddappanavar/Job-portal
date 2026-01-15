/**
 * Job Search Autocomplete Functionality
 * Provides real-time suggestions for job positions and Indian locations
 */

class JobSearchAutocomplete {
    constructor() {
        this.debounceTimer = null;
        this.debounceDelay = 300;
        this.currentFocus = -1;
        this.positionInput = null;
        this.locationInput = null;
        this.positionDropdown = null;
        this.locationDropdown = null;

        this.init();
    }

    init() {
        this.positionInput = document.getElementById('profession');
        this.locationInput = document.getElementById('location');

        if (!this.positionInput || !this.locationInput) {
            console.warn('Job search form inputs not found');
            return;
        }

        this.createDropdowns();
        this.bindEvents();
    }

    createDropdowns() {
        // Create position dropdown
        this.positionDropdown = document.createElement('div');
        this.positionDropdown.className = 'autocomplete-dropdown';
        this.positionDropdown.style.cssText = `
            position: absolute;
            background: white;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            z-index: 1000;
            max-height: 200px;
            overflow-y: auto;
            width: 100%;
            display: none;
        `;
        this.positionInput.parentNode.style.position = 'relative';
        this.positionInput.parentNode.appendChild(this.positionDropdown);

        // Create location dropdown
        this.locationDropdown = document.createElement('div');
        this.locationDropdown.className = 'autocomplete-dropdown';
        this.locationDropdown.style.cssText = `
            position: absolute;
            background: white;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            z-index: 1000;
            max-height: 200px;
            overflow-y: auto;
            width: 100%;
            display: none;
        `;
        this.locationInput.parentNode.style.position = 'relative';
        this.locationInput.parentNode.appendChild(this.locationDropdown);
    }

    bindEvents() {
        // Position input events
        this.positionInput.addEventListener('input', (e) => {
            this.handlePositionInput(e.target.value);
        });

        this.positionInput.addEventListener('keydown', (e) => {
            this.handleKeydown(e, 'position');
        });

        this.positionInput.addEventListener('blur', () => {
            setTimeout(() => this.hideDropdown('position'), 200);
        });

        this.positionInput.addEventListener('focus', (e) => {
            if (e.target.value.length >= 2) {
                this.handlePositionInput(e.target.value);
            }
        });

        // Location input events
        this.locationInput.addEventListener('input', (e) => {
            this.handleLocationInput(e.target.value);
        });

        this.locationInput.addEventListener('keydown', (e) => {
            this.handleKeydown(e, 'location');
        });

        this.locationInput.addEventListener('blur', () => {
            setTimeout(() => this.hideDropdown('location'), 200);
        });

        this.locationInput.addEventListener('focus', (e) => {
            if (e.target.value.length >= 2) {
                this.handleLocationInput(e.target.value);
            }
        });
    }

    handlePositionInput(value) {
        clearTimeout(this.debounceTimer);
        this.currentFocus = -1;

        if (value.length < 2) {
            this.hideDropdown('position');
            return;
        }

        this.debounceTimer = setTimeout(() => {
            this.fetchJobTitles(value);
        }, this.debounceDelay);
    }

    handleLocationInput(value) {
        clearTimeout(this.debounceTimer);
        this.currentFocus = -1;

        if (value.length < 2) {
            this.hideDropdown('location');
            return;
        }

        this.debounceTimer = setTimeout(() => {
            this.fetchLocations(value);
        }, this.debounceDelay);
    }

    async fetchJobTitles(query) {
        try {
            const response = await fetch(`/api/jobs/autocomplete/job-titles/?q=${encodeURIComponent(query)}`);
            const suggestions = await response.json();

            if (suggestions.length > 0) {
                this.showSuggestions(suggestions, 'position', query);
            } else {
                this.showNoResults('position');
            }
        } catch (error) {
            console.error('Error fetching job titles:', error);
            this.showNoResults('position');
        }
    }

    async fetchLocations(query) {
        try {
            const response = await fetch(`/api/jobs/autocomplete/locations/?q=${encodeURIComponent(query)}`);
            const suggestions = await response.json();

            if (suggestions.length > 0) {
                this.showSuggestions(suggestions, 'location', query);
            } else {
                this.showNoResults('location');
            }
        } catch (error) {
            console.error('Error fetching locations:', error);
            this.showNoResults('location');
        }
    }

    showSuggestions(suggestions, type, query) {
        const dropdown = type === 'position' ? this.positionDropdown : this.locationDropdown;
        dropdown.innerHTML = '';

        suggestions.forEach((suggestion, index) => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.style.cssText = `
                padding: 10px 15px;
                cursor: pointer;
                border-bottom: 1px solid #f0f0f0;
                transition: background-color 0.2s;
            `;
            item.innerHTML = this.highlightMatch(suggestion, query);
            item.addEventListener('click', () => {
                this.selectSuggestion(suggestion, type);
            });
            item.addEventListener('mouseenter', () => {
                this.removeActive(dropdown);
                item.classList.add('autocomplete-active');
            });
            dropdown.appendChild(item);
        });

        dropdown.style.display = 'block';
    }

    showNoResults(type) {
        const dropdown = type === 'position' ? this.positionDropdown : this.locationDropdown;
        dropdown.innerHTML = '';

        const item = document.createElement('div');
        item.className = 'autocomplete-item no-results';
        item.style.cssText = `
            padding: 10px 15px;
            color: #666;
            font-style: italic;
        `;
        item.textContent = 'No results found';
        dropdown.appendChild(item);

        dropdown.style.display = 'block';
    }

    highlightMatch(text, query) {
        const regex = new RegExp(`(${query})`, 'gi');
        return text.replace(regex, '<strong>$1</strong>');
    }

    selectSuggestion(suggestion, type) {
        const input = type === 'position' ? this.positionInput : this.locationInput;
        input.value = suggestion;
        this.hideDropdown(type);
        input.focus();
    }

    handleKeydown(e, type) {
        const dropdown = type === 'position' ? this.positionDropdown : this.locationDropdown;
        const items = dropdown.querySelectorAll('.autocomplete-item:not(.no-results)');

        if (items.length === 0) return;

        if (e.key === 'ArrowDown') {
            e.preventDefault();
            this.currentFocus = this.currentFocus < items.length - 1 ? this.currentFocus + 1 : 0;
            this.addActive(items);
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            this.currentFocus = this.currentFocus > 0 ? this.currentFocus - 1 : items.length - 1;
            this.addActive(items);
        } else if (e.key === 'Enter') {
            e.preventDefault();
            if (this.currentFocus > -1 && items[this.currentFocus]) {
                items[this.currentFocus].click();
            }
        } else if (e.key === 'Escape') {
            this.hideDropdown(type);
        }
    }

    addActive(items) {
        this.removeActive(items[this.currentFocus]?.parentNode);
        if (this.currentFocus >= 0 && this.currentFocus < items.length) {
            items[this.currentFocus].classList.add('autocomplete-active');
            items[this.currentFocus].style.backgroundColor = '#f8f9fa';
        }
    }

    removeActive(dropdown) {
        if (!dropdown) return;
        const activeItems = dropdown.querySelectorAll('.autocomplete-active');
        activeItems.forEach(item => {
            item.classList.remove('autocomplete-active');
            item.style.backgroundColor = '';
        });
    }

    hideDropdown(type) {
        const dropdown = type === 'position' ? this.positionDropdown : this.locationDropdown;
        dropdown.style.display = 'none';
        this.currentFocus = -1;
    }
}

// Initialize autocomplete when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    new JobSearchAutocomplete();
});

// Add CSS styles for autocomplete
const autocompleteStyles = `
<style>
.autocomplete-item:hover,
.autocomplete-item.autocomplete-active {
    background-color: #f8f9fa !important;
}

.autocomplete-item strong {
    color: #14b8a6;
    font-weight: 600;
}

.autocomplete-dropdown {
    font-family: inherit;
    font-size: 14px;
}

/* Mobile responsiveness */
@media (max-width: 768px) {
    .autocomplete-dropdown {
        max-height: 150px;
        font-size: 16px; /* Prevent zoom on iOS */
    }

    .autocomplete-item {
        padding: 12px 15px !important;
    }
}
</style>
`;

// Inject styles
document.head.insertAdjacentHTML('beforeend', autocompleteStyles);

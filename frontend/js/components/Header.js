// Header.js - Reusable Header Component
class HeaderComponent extends HTMLElement {
    constructor() {
        super();
        this.attachShadow({ mode: 'open' });
        
        // Initial state
        this.state = {
            loggedIn: false,
            username: ''
        };
    }

    static get observedAttributes() {
        return ['logged-in', 'username'];
    }

    attributeChangedCallback(name, oldValue, newValue) {
        if (name === 'logged-in') {
            this.state.loggedIn = newValue === 'true';
        } else if (name === 'username') {
            this.state.username = newValue || '';
        }
        this.render();
    }

    connectedCallback() {
        this.render();
        this.setupEventListeners();
    }

    setupEventListeners() {
        this.shadowRoot.addEventListener('click', e => {
            if (e.target.matches('#logout-btn')) {
                this.dispatchEvent(new CustomEvent('logout-requested'));
            }
        });
    }

    render() {
        this.shadowRoot.innerHTML = `
            <style>
                :host {
                    display: block;
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                }
                
                header {
                    background-color: #2c3e50;
                    color: white;
                    padding: 1rem 2rem;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
                }
                
                .logo {
                    font-size: 1.5rem;
                    font-weight: bold;
                }
                
                nav ul {
                    display: flex;
                    list-style: none;
                    margin: 0;
                    padding: 0;
                    gap: 1.5rem;
                }
                
                nav a {
                    color: white;
                    text-decoration: none;
                    transition: opacity 0.3s;
                    font-weight: 500;
                }
                
                nav a:hover {
                    opacity: 0.8;
                }
                
                .user-section {
                    display: flex;
                    align-items: center;
                    gap: 1rem;
                }
                
                .user-greeting {
                    font-size: 0.9rem;
                }
                
                .btn {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 0.5rem 1rem;
                    border-radius: 4px;
                    cursor: pointer;
                    transition: background-color 0.3s;
                    font-size: 0.9rem;
                }
                
                .btn:hover {
                    background-color: #c0392b;
                }
            </style>
            
            <header>
                <div class="logo">
                    <a href="/">AppName</a>
                </div>
                
                <nav>
                    <ul>
                        <li><a href="/">Home</a></li>
                        <li><a href="/metrics">Metrics</a></li>
                        <li><a href="/about">About</a></li>
                    </ul>
                </nav>
                
                <div class="user-section">
                    ${this.state.loggedIn
                        ? `<span class="user-greeting">Hello, ${this.state.username}</span>
                           <button id="logout-btn" class="btn">Logout</button>`
                        : `<a href="/login" class="btn">Login</a>`
                    }
                </div>
            </header>
        `;
    }
}

customElements.define('custom-header', HeaderComponent);
/* ============================================================
   main.js  -  All JavaScript of the portfolio website
   ============================================================ */

// ---------- Installable app (PWA) ----------
if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(function () {
        /* app installation not available (e.g. very old browser) */
    });
}

// ---------- Dark / Light mode toggle ----------
function toggleTheme() {
    const html = document.documentElement;
    const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
    html.setAttribute("data-theme", next);
    localStorage.setItem("theme", next);
}

["themeToggle", "themeToggleMobile"].forEach(function (id) {
    const btn = document.getElementById(id);
    if (btn) btn.addEventListener("click", toggleTheme);
});

// ---------- Mobile menu toggle ----------
const menuBtn = document.getElementById("menuBtn");
const navLinks = document.getElementById("navLinks");

if (menuBtn && navLinks) {
    menuBtn.addEventListener("click", function () {
        navLinks.classList.toggle("open");
    });
}

// ---------- Auto-hide flash messages after 5 seconds ----------
document.querySelectorAll(".flash").forEach(function (flash) {
    setTimeout(function () {
        flash.style.transition = "opacity .6s, transform .6s";
        flash.style.opacity = "0";
        flash.style.transform = "translateY(-10px)";
        setTimeout(function () { flash.remove(); }, 600);
    }, 5000);
});

// ---------- Scroll-reveal animation ----------
// Cards and section titles fade + slide up when they enter the screen.
const revealTargets = document.querySelectorAll(
    ".skill-card, .project-card, .stat-card, .section-title, .section-sub, " +
    ".about-photo, .about-text, .admin-heading, .table-wrap"
);

if (revealTargets.length > 0 && "IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                entry.target.classList.add("visible");
                revealObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });

    revealTargets.forEach(function (el, i) {
        el.classList.add("reveal");
        el.style.transitionDelay = (i % 3) * 0.12 + "s";  // small stagger
        revealObserver.observe(el);
    });
}

// ---------- Typing effect on the home page ----------
const typingEl = document.getElementById("typingText");

if (typingEl) {
    const phrases = [
        "Software Engineer",
        "Web Developer",
        "Python Developer",
        "Full-Stack Developer"
    ];
    let phraseIndex = 0;
    let charIndex = 0;
    let deleting = false;

    function typeLoop() {
        const current = phrases[phraseIndex];

        if (!deleting) {
            typingEl.textContent = current.slice(0, ++charIndex);
            if (charIndex === current.length) {
                deleting = true;
                setTimeout(typeLoop, 1600);   // pause at full word
                return;
            }
        } else {
            typingEl.textContent = current.slice(0, --charIndex);
            if (charIndex === 0) {
                deleting = false;
                phraseIndex = (phraseIndex + 1) % phrases.length;
            }
        }
        setTimeout(typeLoop, deleting ? 45 : 90);
    }
    typingEl.textContent = "";
    typeLoop();
}

// ---------- Animate skill bars when they scroll into view ----------
const skillFills = document.querySelectorAll(".skill-fill");

if (skillFills.length > 0) {
    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                const fill = entry.target;
                fill.style.width = fill.dataset.width + "%";
                observer.unobserve(fill);
            }
        });
    }, { threshold: 0.4 });

    skillFills.forEach(function (fill) { observer.observe(fill); });
}

// ---------- Signup form validation ----------
const signupForm = document.getElementById("signupForm");

if (signupForm) {
    signupForm.addEventListener("submit", function (e) {
        const errorEl = document.getElementById("signupError");
        const password = document.getElementById("password").value;
        const confirm = document.getElementById("confirm").value;
        const email = document.getElementById("email").value.trim();

        errorEl.textContent = "";

        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            errorEl.textContent = "Please enter a valid email address.";
            e.preventDefault();
            return;
        }
        if (password.length < 6) {
            errorEl.textContent = "Password must be at least 6 characters long.";
            e.preventDefault();
            return;
        }
        if (password !== confirm) {
            errorEl.textContent = "Passwords do not match.";
            e.preventDefault();
        }
    });
}

// ---------- Login form validation ----------
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", function (e) {
        const errorEl = document.getElementById("loginError");
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        errorEl.textContent = "";

        if (email === "" || password === "") {
            errorEl.textContent = "Please enter your email and password.";
            e.preventDefault();
        }
    });
}

// ---------- Contact form validation ----------
const contactForm = document.getElementById("contactForm");

if (contactForm) {
    contactForm.addEventListener("submit", function (e) {
        const errorEl = document.getElementById("contactError");
        const subject = document.getElementById("subject").value.trim();
        const message = document.getElementById("message").value.trim();

        errorEl.textContent = "";

        if (subject === "" || message === "") {
            errorEl.textContent = "Please write both a subject and a message.";
            e.preventDefault();
            return;
        }
        if (message.length < 10) {
            errorEl.textContent = "Your message is too short (minimum 10 characters).";
            e.preventDefault();
        }
    });
}

// ---------- Reset-password form validation ----------
const resetForm = document.getElementById("resetForm");

if (resetForm) {
    resetForm.addEventListener("submit", function (e) {
        const errorEl = document.getElementById("resetError");
        const code = document.getElementById("code").value.trim();
        const password = document.getElementById("password").value;
        const confirm = document.getElementById("confirm").value;

        errorEl.textContent = "";

        if (code.length !== 6) {
            errorEl.textContent = "The reset code must be 6 digits.";
            e.preventDefault();
            return;
        }
        if (password.length < 6) {
            errorEl.textContent = "Password must be at least 6 characters long.";
            e.preventDefault();
            return;
        }
        if (password !== confirm) {
            errorEl.textContent = "Passwords do not match.";
            e.preventDefault();
        }
    });
}

// ---------- Only digits in the verification code box ----------
const codeInput = document.getElementById("code");

if (codeInput) {
    codeInput.addEventListener("input", function () {
        this.value = this.value.replace(/[^0-9]/g, "").slice(0, 6);
    });
}

// ---------- Confirm before deleting in the admin panel ----------
document.querySelectorAll(".delete-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
        if (!confirm("Are you sure you want to delete this? This cannot be undone.")) {
            e.preventDefault();
        }
    });
});

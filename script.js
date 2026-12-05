
// DEMO DATA STORAGE

let currentUser = null;
let studentProfile = {};
let quizScore = 0;

let opportunities = [
    {
        id: 1,
        title: "Web Development Internship",
        type: "Internship",
        skills: ["HTML", "CSS", "JavaScript"],
        description: "Learn frontend development through practical projects."
    },
    {
        id: 2,
        title: "Python Programming Internship",
        type: "Internship",
        skills: ["Python", "SQL"],
        description: "Develop programming and database skills."
    },
    {
        id: 3,
        title: "National Hackathon",
        type: "Hackathon",
        skills: ["Python", "JavaScript", "Problem Solving"],
        description: "Build innovative solutions with a team."
    },
    {
        id: 4,
        title: "Technology Scholarship",
        type: "Scholarship",
        skills: ["Python", "Communication", "Problem Solving"],
        description: "A sample scholarship opportunity for students."
    }
];

let savedOpportunities = [];

// NAVIGATION

function showSection(id) {
    document.getElementById(id).scrollIntoView({
        behavior: "smooth"
    });
}

// REGISTRATION

async function register() {
    let name = document.getElementById("regName").value.trim();
    let email = document.getElementById("regEmail").value.trim().toLowerCase();
    let password = document.getElementById("regPassword").value;

    if (!name || !email || !password) {
        alert("Please fill all registration fields.");
        return;
    }

    if (password.length < 8) {
        alert("Password must contain at least 8 characters.");
        return;
    }

    let users = JSON.parse(localStorage.getItem("users")) || [];

    if (users.some(user => user.email === email)) {
        alert("This email is already registered.");
        return;
    }

    if (!crypto.subtle) {
        alert("Secure browser support is required. Use Live Server.");
        return;
    }

    const encoded = new TextEncoder().encode(password);
    const hashBuffer = await crypto.subtle.digest("SHA-256", encoded);
    const hash = Array.from(new Uint8Array(hashBuffer))
        .map(byte => byte.toString(16).padStart(2, "0"))
        .join("");

    users.push({ name, email, hash });

    localStorage.setItem("users", JSON.stringify(users));

    document.getElementById("authMessage").textContent =
        "Registration successful! You can now log in.";
}

// LOGIN

async function login() {
    let email = document.getElementById("loginEmail").value.trim().toLowerCase();
    let password = document.getElementById("loginPassword").value;

    let users = JSON.parse(localStorage.getItem("users")) || [];

    if (!email || !password) {
        alert("Enter your email and password.");
        return;
    }

    const encoded = new TextEncoder().encode(password);
    const hashBuffer = await crypto.subtle.digest("SHA-256", encoded);
    const hash = Array.from(new Uint8Array(hashBuffer))
        .map(byte => byte.toString(16).padStart(2, "0"))
        .join("");

    let user = users.find(
        item => item.email === email && item.hash === hash
    );

    if (user) {
        currentUser = user;
        document.getElementById("authMessage").textContent =
            "Welcome " + user.name + "! Login successful.";

        showSection("profile");
    } else {
        alert("Invalid email or password.");
    }
}

// SAVE STUDENT PROFILE

function saveProfile() {
    let name = document.getElementById("studentName").value.trim();
    let education = document.getElementById("education").value.trim();
    let college = document.getElementById("college").value.trim();

    let skills = document.getElementById("skills").value
        .split(",")
        .map(skill => skill.trim().toLowerCase())
        .filter(Boolean);

    let interests = document.getElementById("interests").value.trim();
    let projects = document.getElementById("projects").value.trim();

    if (!name || skills.length === 0) {
        alert("Please enter your name and at least one skill.");
        return;
    }

    studentProfile = {
        name,
        education,
        college,
        skills,
        interests,
        projects
    };

    localStorage.setItem("studentProfile", JSON.stringify(studentProfile));

    alert("Student profile saved successfully!");
}

// RESUME TEXT EXTRACTION AND PROFILE ANALYSIS

async function analyzeProfile() {
    let file = document.getElementById("resumeFile").files[0];
    let resumeText = "";

    if (file) {
        if (!file.name.toLowerCase().endsWith(".txt")) {
            alert("For this demo, please upload a TXT resume.");
            return;
        }

        resumeText = await file.text();
    }

    let profile = studentProfile;

    if (!profile.name) {
        saveProfile();
        profile = studentProfile;
    }

    let skills = profile.skills || [];

    let analysis = `
        <h3>Profile Analysis</h3>
        <p><b>Name:</b> ${escapeHTML(profile.name || "")}</p>
        <p><b>Education:</b> ${escapeHTML(profile.education || "Not provided")}</p>
        <p><b>Skills:</b> ${skills.map(escapeHTML).join(", ")}</p>
        <p><b>Interests:</b> ${escapeHTML(profile.interests || "Not provided")}</p>
        <p><b>Projects:</b> ${escapeHTML(profile.projects || "Not provided")}</p>
        <p><b>Resume:</b> ${resumeText ? "TXT resume uploaded" : "No resume uploaded"}</p>
        <p>Your profile is ready for opportunity matching.</p>
    `;

    document.getElementById("profileResult").innerHTML = analysis;
}

// QUIZ QUESTIONS

let quizQuestions = {
    Python: [
        {
            q: "Which keyword is used to define a function in Python?",
            options: ["function", "def", "define", "fun"],
            answer: "def"
        },
        {
            q: "Which data type stores True or False?",
            options: ["int", "string", "bool", "float"],
            answer: "bool"
        },
        {
            q: "Which symbol is used for comments in Python?",
            options: ["//", "#", "/*", "--"],
            answer: "#"
        }
    ],

    HTML: [
        {
            q: "What does HTML stand for?",
            options: [
                "Hyper Text Markup Language",
                "High Text Machine Language",
                "Hyper Tool Multi Language",
                "None"
            ],
            answer: "Hyper Text Markup Language"
        },
        {
            q: "Which tag creates a paragraph?",
            options: ["<h1>", "<p>", "<br>", "<div>"],
            answer: "<p>"
        }
    ],

    JavaScript: [
        {
            q: "Which keyword declares a variable that can be reassigned?",
            options: ["let", "const", "static", "define"],
            answer: "let"
        },
        {
            q: "Which method prints output in the console?",
            options: ["print()", "echo()", "console.log()", "display()"],
            answer: "console.log()"
        }
    ],

    SQL: [
        {
            q: "Which command retrieves data from a table?",
            options: ["GET", "SELECT", "OPEN", "FETCH ALL"],
            answer: "SELECT"
        },
        {
            q: "Which command adds new records?",
            options: ["INSERT", "UPDATE", "DELETE", "DROP"],
            answer: "INSERT"
        }
    ]
};

let activeQuestions = [];

// START QUIZ

function startQuiz() {
    let subject = document.getElementById("quizSubject").value;
    activeQuestions = quizQuestions[subject];

    let html = "";

    activeQuestions.forEach((question, index) => {
        html += `
            <div class="question">
                <h4>${index + 1}. ${escapeHTML(question.q)}</h4>
        `;

        question.options.forEach(option => {
            html += `
                <label>
                    <input type="radio" name="question${index}"
                    value="${escapeHTML(option)}" style="width:auto">
                    ${escapeHTML(option)}
                </label>
            `;
        });

        html += "</div>";
    });

    html += `<button onclick="submitQuiz()">Submit Quiz</button>`;

    document.getElementById("quizArea").innerHTML = html;
    document.getElementById("quizResult").innerHTML = "";
}

// EVALUATE QUIZ

function submitQuiz() {
    let score = 0;

    activeQuestions.forEach((question, index) => {
        let selected = document.querySelector(
            `input[name="question${index}"]:checked`
        );

        if (selected && selected.value === question.answer) {
            score++;
        }
    });

    quizScore = Math.round((score / activeQuestions.length) * 100);

    document.getElementById("quizResult").innerHTML = `
        <h3>Your Score: ${score}/${activeQuestions.length}</h3>
        <h3>Knowledge Level: ${quizScore}%</h3>
        <p>${quizScore >= 70 ?
            "Good work! Keep improving your skills." :
            "Keep learning and practising to improve your knowledge."}</p>
    `;
}

// OPPORTUNITY MATCHING

function findMatches() {
    if (!studentProfile.skills || studentProfile.skills.length === 0) {
        alert("Please save your student profile first.");
        showSection("profile");
        return;
    }

    let studentSkills = studentProfile.skills.map(skill =>
        skill.toLowerCase()
    );

    let html = "";

    opportunities.forEach(opportunity => {
        let matchedSkills = opportunity.skills.filter(skill =>
            studentSkills.includes(skill.toLowerCase())
        );

        let percentage = Math.round(
            (matchedSkills.length / opportunity.skills.length) * 100
        );

        let missingSkills = opportunity.skills.filter(skill =>
            !studentSkills.includes(skill.toLowerCase())
        );

        html += `
            <div class="opportunity">
                <h3>${escapeHTML(opportunity.title)}</h3>
                <p><b>Type:</b> ${escapeHTML(opportunity.type)}</p>
                <p>${escapeHTML(opportunity.description)}</p>
                <p class="match">Skill Match: ${percentage}%</p>
                <p><b>Matching skills:</b>
                    ${matchedSkills.map(escapeHTML).join(", ") || "None"}
                </p>
                <p><b>Skills to develop:</b>
                    ${missingSkills.map(escapeHTML).join(", ") || "None"}
                </p>
                <button onclick="saveOpportunity(${opportunity.id})">
                    Bookmark
                </button>
            </div>
        `;
    });

    document.getElementById("opportunityList").innerHTML = html;
}

// BOOKMARK OPPORTUNITY

function saveOpportunity(id) {
    if (savedOpportunities.includes(id)) {
        alert("Already bookmarked.");
        return;
    }

    savedOpportunities.push(id);
    localStorage.setItem(
        "savedOpportunities",
        JSON.stringify(savedOpportunities)
    );

    alert("Opportunity bookmarked!");
    displayTracker();
}

// APPLICATION TRACKER

function displayTracker() {
    let html = "";

    if (savedOpportunities.length === 0) {
        html = "<p>No bookmarked opportunities yet.</p>";
    }

    savedOpportunities.forEach(id => {
        let opportunity = opportunities.find(item => item.id === id);

        if (!opportunity) return;

        html += `
            <div class="opportunity">
                <h3>${escapeHTML(opportunity.title)}</h3>
                <p>${escapeHTML(opportunity.type)}</p>
                <label>Application Status</label>
                <select onchange="updateStatus(${id}, this.value)">
                    <option value="Not Applied">Not Applied</option>
                    <option value="Applied">Applied</option>
                    <option value="Selected">Selected</option>
                </select>
                <button onclick="removeOpportunity(${id})">Remove</button>
            </div>
        `;
    });

    document.getElementById("trackerList").innerHTML = html;
}

function updateStatus(id, status) {
    let statuses = JSON.parse(localStorage.getItem("statuses")) || {};
    statuses[id] = status;
    localStorage.setItem("statuses", JSON.stringify(statuses));
}

function removeOpportunity(id) {
    savedOpportunities = savedOpportunities.filter(item => item !== id);

    localStorage.setItem(
        "savedOpportunities",
        JSON.stringify(savedOpportunities)
    );

    displayTracker();
}

// BASIC HTML ESCAPING FOR USER INPUT

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

// LOAD SAVED DATA

window.addEventListener("DOMContentLoaded", () => {
    studentProfile = JSON.parse(
        localStorage.getItem("studentProfile")
    ) || {};

    savedOpportunities = JSON.parse(
        localStorage.getItem("savedOpportunities")
    ) || [];

    displayTracker();
});

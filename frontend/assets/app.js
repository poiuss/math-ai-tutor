async function login() {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  try {
    const response = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });

    const data = await response.json();

    if (data.success) {
      localStorage.setItem("username", username);
      window.location.href = "app.html";
      return;
    }

    document.getElementById("error-msg").innerText =
      "아이디 또는 비밀번호가 일치하지 않습니다.";
  } catch (error) {
    document.getElementById("error-msg").innerText = "서버 연결 오류";
  }
}

function initApp() {
  const username = localStorage.getItem("username");

  if (!username) {
    window.location.href = "login.html";
    return;
  }

  document.getElementById("sidebar-title").innerText = `🎓 ${username}의 교실`;
  goPage("today");
}

async function goPage(pageName) {
  const res = await fetch(`pages/${pageName}.html`);
  const html = await res.text();
  document.getElementById("page-container").innerHTML = html;

  if (pageName === "today") {
    renderToday();
  }
}

function goHome() {
  localStorage.setItem("step", "select_unit");
  goPage("today");
}

function renderToday() {
    const step = localStorage.getItem("step") || "select_unit";

    // today.html 안에 step 섹션들 토글
    const steps = [
        "select_unit",
        "explain",
        "student_explain",
        "explain_feedback",
        "re_explain",
        "ask_question",
        "evaluation"
    ];

    steps.forEach((s) => {
        const el = document.getElementById(`step-${s}`);
        if (!el) return;
        el.style.display = (s === step) ? "block" : "none";
    });

    // 버튼 이벤트(중복 방지)
    const bindOnce = (id, handler) => {
        const btn = document.getElementById(id);
        if (!btn) return;
        if (btn.dataset.bound === "1") return;
        btn.dataset.bound = "1";
        btn.addEventListener("click", handler);
    };

    // STEP: select_unit → explain
    bindOnce("btn-start", () => {
        const unit = document.getElementById("unit-select").value;
        if (!unit) return;

        localStorage.setItem("selected_unit", unit);

        // 화면에 단원명 넣기
        const t1 = document.getElementById("unit-title-explain");
        const t2 = document.getElementById("unit-title-student");
        if (t1) t1.innerText = unit;
        if (t2) t2.innerText = unit;

        localStorage.setItem("step", "explain");
        renderToday();
    });

    // explain → student_explain
    bindOnce("btn-go-student", () => {
        localStorage.setItem("step", "student_explain");
        renderToday();
    });

    // student_explain → explain_feedback
    bindOnce("btn-student-done", () => {
        localStorage.setItem("step", "explain_feedback");
        renderToday();
    });

    // explain_feedback → ask_question
    bindOnce("btn-go-quiz", () => {
        localStorage.setItem("step", "ask_question");
        renderToday();
    });

    // explain_feedback → re_explain
    bindOnce("btn-go-reexplain", () => {
        localStorage.setItem("step", "re_explain");
        renderToday();
    });

    // re_explain → ask_question
    bindOnce("btn-reexplain-done", () => {
        localStorage.setItem("step", "ask_question");
        renderToday();
    });

    // ask_question → evaluation
    bindOnce("btn-submit", () => {
        localStorage.setItem("step", "evaluation");
        renderToday();
    });

    // evaluation → ask_question (다른 문제)
    bindOnce("btn-next-problem", () => {
        localStorage.setItem("step", "ask_question");
        renderToday();
    });

    // evaluation → explain (다음 단원)
    bindOnce("btn-next-unit", () => {
        localStorage.setItem("step", "select_unit");
        renderToday();
    });
}
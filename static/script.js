// Selecting all required elements
const start_btn = document.querySelector(".start_btn button");
const info_box = document.querySelector(".info_box");
const exit_btn = info_box.querySelector(".buttons .quit");
const continue_btn = info_box.querySelector(".buttons .restart");
const quiz_box = document.querySelector(".quiz_box");
const result_box = document.querySelector(".result_box");
const option_list = document.querySelector(".option_list");
const time_line = document.querySelector("header .time_line");
const timeText = document.querySelector(".timer .time_left_txt");
const timeCount = document.querySelector(".timer .timer_sec");
const waitTxt = document.querySelector(".result_box .wait_text");
const cameraPanel = document.getElementById("cameraPanel");
const stopCameraPanel = document.getElementById("stopCameraPanel");
const cameraFeed = document.getElementById("videoElement");
const browserCamera = document.getElementById("browserCamera");
const next_btn = document.querySelector("footer .next_btn");
const bottom_ques_counter = document.querySelector("footer .total_que");

let que_count = 0;
let que_numb = 1;
let userScore = 0;
let timeValue = 15;
let widthValue = 0;
let counter;
let counterLine;
let stream;

let tickIconTag = '<div class="icon tick"><i class="fas fa-check"></i></div>';
let crossIconTag = '<div class="icon cross"><i class="fas fa-times"></i></div>';

// Start button clicked
start_btn.onclick = () => {
    info_box.classList.add("activeInfo");
};

// Exit button clicked
exit_btn.onclick = () => {
    stopBrowserCamera();
    fetch("/stop_camera", { method: "POST" }).finally(() => location.replace("/"));
};

// Continue button clicked
continue_btn.onclick = () => {
    startCamera();
    info_box.classList.remove("activeInfo"); // Hide info box
    quiz_box.classList.add("activeQuiz"); // Show quiz box
    showQuestions(que_count);
    queCounter(que_numb);
    startTimer(timeValue);
    startTimerLine(widthValue);
};

// Show questions and options
function showQuestions(index) {
    const que_text = document.querySelector(".que_text");

    let que_tag = `<span>${questions[index].numb}. ${questions[index].question}</span>`;
    let option_tag = questions[index].options.map(opt => `<div class="option"><span>${opt}</span></div>`).join('');

    que_text.innerHTML = que_tag;
    option_list.innerHTML = option_tag;

    const options = option_list.querySelectorAll(".option");
    options.forEach(opt => opt.setAttribute("onclick", "optionSelected(this)"));
}

// Option selected
function optionSelected(answer) {
    clearInterval(counter);
    clearInterval(counterLine);

    let userAns = answer.textContent;
    let correctAns = questions[que_count].answer;
    const allOptions = option_list.children.length;

    if (userAns === correctAns) {
        userScore++;
        answer.classList.add("correct");
        answer.insertAdjacentHTML("beforeend", tickIconTag);
    } else {
        answer.classList.add("incorrect");
        answer.insertAdjacentHTML("beforeend", crossIconTag);

        for (let i = 0; i < allOptions; i++) {
            if (option_list.children[i].textContent === correctAns) {
                option_list.children[i].classList.add("correct");
                option_list.children[i].insertAdjacentHTML("beforeend", tickIconTag);
            }
        }
    }

    for (let i = 0; i < allOptions; i++) {
        option_list.children[i].classList.add("disabled");
    }

    next_btn.classList.add("show");
}

// Next button clicked
next_btn.onclick = () => {
    if (que_count < questions.length - 1) {
        que_count++;
        que_numb++;
        showQuestions(que_count);
        queCounter(que_numb);
        clearInterval(counter);
        clearInterval(counterLine);
        startTimer(timeValue);
        startTimerLine(widthValue);
        timeText.textContent = 'Time Left';
        next_btn.classList.remove("show");
    } else {
        clearInterval(counter);
        clearInterval(counterLine);
        showResult();
    }
};

// Question counter
function queCounter(index) {
    let totalQueCountTag = `<span><p>${index}</p> of <p>${questions.length}</p> Questions</span>`;
    bottom_ques_counter.innerHTML = totalQueCountTag;
}

// Start timer countdown
function startTimer(time) {
    counter = setInterval(() => {
        timeCount.textContent = time;
        time--;

        if (time < 10) {
            timeCount.textContent = "0" + timeCount.textContent;
        }

        if (time < 0) {
            clearInterval(counter);
            timeText.textContent = "Time Off";
            const allOptions = option_list.children.length;
            let correctAns = questions[que_count].answer;

            for (let i = 0; i < allOptions; i++) {
                if (option_list.children[i].textContent === correctAns) {
                    option_list.children[i].classList.add("correct");
                    option_list.children[i].insertAdjacentHTML("beforeend", tickIconTag);
                }
                option_list.children[i].classList.add("disabled");
            }

            next_btn.classList.add("show");
        }
    }, 1000);
}

// Start timer line animation
function startTimerLine(time) {
    counterLine = setInterval(() => {
        time++;
        time_line.style.width = time + "px";
        if (time > 549) {
            clearInterval(counterLine);
        }
    }, 29);
}

// Show final result
function showResult() {
    info_box.classList.remove("activeInfo");
    quiz_box.classList.remove("activeQuiz");
    result_box.classList.add("activeResult");

    const scoreText = result_box.querySelector(".score_text");

    let scoreTag = userScore > 3
        ? `<span>Congrats! You got <p>${userScore}</p> out of <p>${questions.length}</p></span>`
        : `<span>Nice, You got <p>${userScore}</p> out of <p>${questions.length}</p></span>`;

    scoreText.innerHTML = scoreTag;
    stopBrowserCamera();
    cameraPanel?.classList.add("hidden");
    stopCameraPanel?.classList.add("hidden");
    fetch("/stop_camera", { method: "POST" }).catch(console.error);
    

    // setTimeout(() => {
    //     window.location.href = 'http://127.0.0.1:5000';
    // }, 10000);
}

function startCamera() {
    // The local Flask process owns the camera and performs the analysis.
    cameraPanel?.classList.remove("hidden");
    stopCameraPanel?.classList.remove("hidden");
    browserCamera?.classList.add("hidden");
    if (cameraFeed) {
        cameraFeed.src = cameraFeed.dataset.feedUrl;
        cameraFeed.classList.remove("hidden");
    }
}

function stopBrowserCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    if (browserCamera) {
        browserCamera.srcObject = null;
        browserCamera.classList.add("hidden");
    }
    cameraFeed?.removeAttribute("src");
}

window.stopBrowserCamera = stopBrowserCamera;

window.addEventListener("beforeunload", stopBrowserCamera);

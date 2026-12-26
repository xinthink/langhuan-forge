/* Generic quiz widget.
 *
 * Markup contract:
 *   <script type="application/json" id="quiz-l1">
 *     {"title":"…","verdicts":{"all":"…","some":"…","none":"…"},
 *      "questions":[{"q":"…","options":["…","…"],"answer":1,"explain":"…"}]}
 *   </script>
 *   <section class="quiz" data-quiz="quiz-l1"></section>
 *
 * Authoring rules that the script cannot enforce:
 *   - every option in a question is the same length (words and, ideally, characters)
 *   - the correct answer's position varies across questions
 *   - no formatting difference reveals the answer
 */
(function () {
  "use strict";

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function build(root, data) {
    root.innerHTML = "";

    var total = data.questions.length;
    var answered = 0;
    var correct = 0;

    if (data.title) root.appendChild(el("p", "quiz__title", data.title));

    var score = el("div", "quiz__score");
    var scoreText = el("span", "quiz__score-text", "");
    var reset = el("button", "quiz__reset", "重做");
    reset.type = "button";
    reset.style.display = "none";
    score.appendChild(scoreText);

    var live = el("div", "");
    live.setAttribute("aria-live", "polite");

    function updateScore() {
      if (answered > 0) reset.style.display = "";
      if (answered < total) {
        scoreText.textContent = "已答 " + answered + " / " + total + " · 答对 " + correct;
        score.appendChild(live); // keep live region in the tree, before reset
        if (!score.contains(reset)) score.appendChild(reset);
        return;
      }
      var verdicts = data.verdicts || {};
      var verdict =
        correct === total
          ? verdicts.all || "全对。这一课的核心判断你已经拿住了。"
          : correct === 0
          ? verdicts.none || "先回到对应小节读一遍，再点「重做」。"
          : verdicts.some || "差一点。看每条反馈的依据，回去核对。";
      scoreText.textContent = "答对 " + correct + " / " + total + " · " + verdict;
      score.appendChild(live);
      if (!score.contains(reset)) score.appendChild(reset);
    }

    var questions = [];
    data.questions.forEach(function (q, i) {
      var wrap = el("div", "quiz__q");
      var prompt = el("p", "quiz__prompt");
      prompt.appendChild(el("span", "quiz__n", "Q" + (i + 1)));
      prompt.appendChild(el("span", "", q.q));
      wrap.appendChild(prompt);

      var opts = el("div", "quiz__options");
      opts.setAttribute("role", "group");
      opts.setAttribute("aria-label", "Q" + (i + 1));

      var feedback = el("p", "quiz__feedback");
      feedback.setAttribute("aria-live", "polite");

      var buttons = [];
      q.options.forEach(function (text, oi) {
        var b = el("button", "quiz__opt", text);
        b.type = "button";
        b.dataset.index = String(oi);
        b.addEventListener("click", function () {
          if (b.disabled) return;
          var isRight = oi === q.answer;
          buttons.forEach(function (other, j) {
            other.disabled = true;
            if (j === q.answer) other.classList.add("quiz__opt--correct");
            else if (j === oi) other.classList.add("quiz__opt--wrong");
            else other.classList.add("quiz__opt--muted");
          });
          feedback.classList.add("is-visible", isRight ? "is-good" : "is-bad");
          feedback.textContent = (isRight ? "对。 " : "不对。 ") + (q.explain || "");
          live.textContent = (isRight ? "正确，" : "错误，") + q.q;
          answered += 1;
          if (isRight) correct += 1;
          updateScore();
        });
        buttons.push(b);
        opts.appendChild(b);
      });

      wrap.appendChild(opts);
      wrap.appendChild(feedback);
      root.appendChild(wrap);
      questions.push(wrap);
    });

    root.appendChild(score);
    updateScore();

    reset.addEventListener("click", function () {
      build(root, data);
    });
  }

  function init() {
    var mounts = document.querySelectorAll("[data-quiz]");
    Array.prototype.forEach.call(mounts, function (root) {
      var id = root.getAttribute("data-quiz");
      var dataEl = id ? document.getElementById(id) : null;
      if (!dataEl) {
        console.warn("quiz: missing data element for", id);
        return;
      }
      var data;
      try {
        data = JSON.parse(dataEl.textContent);
      } catch (err) {
        console.error("quiz: bad JSON in", id, err);
        return;
      }
      build(root, data);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

const main = document.getElementById("observablehq-main");
main.tabIndex = -1;

const skip = document.createElement("a");
skip.className = "skip-link";
skip.href = "#observablehq-main";
skip.textContent = "Skip to main content";
document.body.prepend(skip);

const makeKeyboardSortable = () => {
  for (const th of main.querySelectorAll("th")) {
    if (!th.onclick || th.hasAttribute("tabindex")) continue;
    th.tabIndex = 0;
    th.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      th.click();
    });
  }
};
new MutationObserver(makeKeyboardSortable).observe(main, {childList: true, subtree: true});
makeKeyboardSortable();

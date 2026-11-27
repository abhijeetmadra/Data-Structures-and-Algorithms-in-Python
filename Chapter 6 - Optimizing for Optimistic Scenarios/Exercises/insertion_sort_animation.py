"""
Insertion sort, animated
[LLM Generated for understanding the algorithm via visualization]
========================

Insertion sort is how most people sort a hand of playing cards:
take the next card, slide it left past every card that is bigger,
and drop it into the gap. The left part of the list is always sorted.

Run it (you need matplotlib:  pip install matplotlib)

    python insertion_sort_animation.py             # play the animation in a window
    python insertion_sort_animation.py 7 3 9 2 6   # try your own numbers
    python insertion_sort_animation.py --gif       # save it as insertion_sort.gif

Click Pause in the window to freeze the current frame, then Resume to continue.
Click Reset to return to the first frame. Each step highlights one line of Python.
"""

import re
import sys

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.transforms import offset_copy
from matplotlib.widgets import Button

NUMBERS = [5, 2, 8, 1, 9, 3]  # the list to sort - change it!
SPEED = 1.0                   # 2 = twice as fast, 0.5 = half speed


# =====================================================================
# 1. Insertion sort itself. These few lines are the whole algorithm.
# =====================================================================

def insertion_sort(aList: list) -> list:
    for index in range(1, len(aList)):
        temp_value = aList[index]
        position = index - 1

        while position >= 0:
            if aList[position] > temp_value:
                aList[position + 1] = aList[position]
                # Move left so position + 1 points to the new gap.
                position = position - 1
            else:
                break

        aList[position + 1] = temp_value  # Fill the gap with the saved value.

    return aList


# =====================================================================
# 2. The same algorithm again, but it takes a snapshot after every
#    small step so we can animate it.
# =====================================================================

def record_steps(numbers):
    aList = list(numbers)
    bars = list(range(len(aList)))  # bars[k] = which bar sits in slot k
    steps = []
    index = position = temp_value = None

    def snap(kind, caption, line, sorted_upto, held=None, gap=None,
             compare=None, index=None, position=None, temp_value=None):
        value_at_position = value_after_position = None
        if position is not None:
            # Read the list itself, including any value hidden by the visual gap.
            value_after_position = aList[position + 1]
            if position >= 0:
                value_at_position = aList[position]
        steps.append(dict(kind=kind, caption=caption, line=line,
                          sorted_upto=sorted_upto, slots=list(bars),
                          held=held, gap=gap, compare=compare,
                          index=index, position=position, temp_value=temp_value,
                          value_at_position=value_at_position,
                          value_after_position=value_after_position))

    snap("start", f"Start: one card on its own is already sorted, "
                  f"so {show(aList[0])} is our sorted part.",
         line=0, sorted_upto=1)

    for index in range(1, len(aList)):
        snap("loop", f"Move to index {index}.",
             line=1, sorted_upto=index, index=index)

        temp_value = aList[index]
        held = bars[index]
        now = dict(sorted_upto=index + 1, held=held, index=index,
                   temp_value=temp_value)
        snap("pick", f"Pick up {show(temp_value)}, the next card. "
                     f"Where does it fit on the left?",
             line=2, gap=index, **now)

        position = index - 1
        snap("position", f"Start at position {position}, one slot to the left.",
             line=3, gap=index, position=position, **now)

        while position >= 0:
            snap("guard", f"position is {position}, so there's a card to compare.",
                 line=4, gap=position + 1, position=position, **now)
            if aList[position] > temp_value:
                left = aList[position]
                shifted_to = position + 1
                snap("compare", f"Is {show(left)} bigger than {show(temp_value)}?   "
                                f"Yes → slide {show(left)} one step right.",
                     line=5, gap=shifted_to, compare=bars[position],
                     position=position, **now)
                aList[position + 1] = aList[position]
                bars[shifted_to] = bars[position]
                snap("shift", f"Copy {show(left)} into slot {shifted_to}.",
                     line=6, gap=position, position=position, **now)
                position = position - 1
                snap("decrement", f"position is now {position}, so the gap is at slot {position + 1}.",
                     line=7, gap=position + 1, position=position, **now)
            else:
                left = aList[position]
                if position + 1 == index:
                    verdict = f"{show(temp_value)} is already in the right spot."
                else:
                    verdict = f"{show(temp_value)} belongs right after {show(left)}."
                snap("stop", f"Is {show(left)} bigger than {show(temp_value)}?   "
                             f"No → {verdict}",
                     line=5, gap=position + 1, compare=bars[position],
                     position=position, **now)
                snap("else_", "The comparison is false, so take the else branch.",
                     line=8, gap=position + 1, position=position, **now)
                snap("break_", "Exit the while loop.",
                     line=9, gap=position + 1, position=position, **now)
                break
        else:
            snap("edge", f"Nothing left to compare (position = -1) → "
                         f"{show(temp_value)} goes at the very start.",
                 line=4, gap=position + 1, position=position, **now)

        aList[position + 1] = temp_value
        bars[position + 1] = held
        snap("drop", f"Drop {show(temp_value)} into the gap at slot {position + 1}, "
                     f"the current value of position + 1.",
             line=10, sorted_upto=index + 1, index=index,
             position=position, temp_value=temp_value)

    snap("done", "Done! Every card is in order:   " + ", ".join(map(show, aList)),
         line=11, sorted_upto=len(aList), index=index,
         position=position, temp_value=temp_value)
    return steps


def show(value):
    """Format a number for display: 5 -> '5', 2.50 -> '2.5'."""
    return f"{value:g}" if isinstance(value, float) else str(value)


# =====================================================================
# 3. Drawing. You don't need this part to understand insertion sort;
#    it just turns the snapshots into a smooth animation.
# =====================================================================

FPS = 20
MOVE = 0.5    # seconds that sliding, lifting or dropping a card takes
FADE = 0.15   # seconds for a colour change
HOLD = dict(start=2.0, loop=0.6, pick=1.1, position=0.7, guard=0.7,
            compare=1.0, shift=0.3, decrement=0.7, stop=1.4, else_=0.6, break_=0.6,
            edge=1.4, drop=0.7, done=3.0)  # seconds to pause after each step

GREEN, GREY, ORANGE, BLUE = "#00a37a", "#cfd4db", "#f47230", "#257de0"
INK, MUTED = "#1f2328", "#6e7781"
LIFT = 1.3     # how high the card in your hand floats above the others
BAR_W = 0.72   # bar width (1.0 = bars touch)

CODE = [
    "def insertion_sort(aList: list) -> list:",
    "    for index in range(1, len(aList)):",
    "        temp_value = aList[index]",
    "        position = index - 1",
    "        while position >= 0:",
    "            if aList[position] > temp_value:",
    "                aList[position + 1] = aList[position]",
    "                position = position - 1",
    "            else:",
    "                break",
    "        aList[position + 1] = temp_value",
    "    return aList",
]
KEYWORDS = {"def", "for", "in", "while", "if", "else", "break", "return"}
NAMES = {"insertion_sort", "range", "len", "list"}


def bar_heights(numbers):
    """Bar heights between 0.15 and 1.0, so even the smallest number shows."""
    lo, hi = min(numbers), max(numbers)
    if lo == hi:
        return [0.6] * len(numbers)
    return [0.15 + 0.85 * (v - lo) / (hi - lo) for v in numbers]


def picture(step, heights):
    """Where every bar is, and what colour it has, in one snapshot."""
    pos, color = {}, {}
    for slot, bar in enumerate(step["slots"]):
        if slot == step["gap"]:
            continue                        # this slot is the empty gap
        pos[bar] = (slot, 0.0)
        color[bar] = (BLUE if bar == step["compare"] else
                      GREEN if slot < step["sorted_upto"] else GREY)
    held = step["held"]
    if held is not None:                    # temp_value floats above the gap
        pos[held] = (step["gap"], LIFT)
        color[held] = ORANGE
    return dict(
        step=step, pos=pos,
        color={bar: to_rgb(c) for bar, c in color.items()},
        hole=None if held is None else (step["gap"], heights[held]),
        hole_alpha=0.0 if held is None else 1.0,
        boundary=step["sorted_upto"],
    )


def blend(p, q, t):
    """A frame part-way (t from 0 to 1) between pictures p and q."""
    def mix(a, b):
        return a + (b - a) * t

    if p["hole"] is None or q["hole"] is None:
        hole = q["hole"] or p["hole"]       # fading in or out: don't slide
    else:
        hole = (mix(p["hole"][0], q["hole"][0]), q["hole"][1])
    return dict(
        step=q["step"],
        pos={bar: (mix(p["pos"][bar][0], x), mix(p["pos"][bar][1], y))
             for bar, (x, y) in q["pos"].items()},
        color={bar: tuple(map(mix, p["color"][bar], c))
               for bar, c in q["color"].items()},
        hole=hole,
        hole_alpha=mix(p["hole_alpha"], q["hole_alpha"]),
        boundary=mix(p["boundary"], q["boundary"]),
    )


def smooth(t):
    """Ease in and out, so movements start and stop gently."""
    return t * t * (3 - 2 * t)


def build_frames(steps, heights):
    def pause(step):
        return round(HOLD[step["kind"]] * FPS / SPEED)

    pics = [picture(s, heights) for s in steps]
    frames = [pics[0]] * pause(steps[0])
    for p, q in zip(pics, pics[1:]):
        moving = p["pos"] != q["pos"] or p["hole_alpha"] != q["hole_alpha"]
        count = max(1, round((MOVE if moving else FADE) * FPS / SPEED))
        frames += [blend(p, q, smooth(k / count)) for k in range(1, count + 1)]
        frames += [q] * pause(q["step"])
    return frames


def line_y(k):
    """Vertical position (0 to 1) of code line k inside the code panel."""
    return 0.84 - k * 0.058


def draw_code(ax, fig, line, y, size=10.5):
    """Write one line of code with simple syntax colours."""
    column = 0
    for token in re.findall(r"\w+|\W+", line):
        color = ("#cf222e" if token in KEYWORDS else
                 "#8250df" if token in NAMES else
                 "#0550ae" if token.isdigit() else INK)
        shifted = offset_copy(ax.transAxes, fig=fig, units="points",
                              x=column * 0.602 * size)  # monospace width
        ax.text(0.05, y - 0.013, token, transform=shifted, fontsize=size,
                color=color, fontfamily="DejaVu Sans Mono", va="baseline",
                zorder=2)
        column += len(token)


def bracket(line, label, x0, x1, y=-0.27):
    """Draw a bracket under the slots from x0 to x1, with its label."""
    if x1 - x0 < 0.3:                       # nothing left to bracket
        line.set_data([], [])
        label.set_visible(False)
        return
    line.set_data([x0, x0, x1, x1], [y + 0.06, y, y, y + 0.06])
    label.set_position(((x0 + x1) / 2, y - 0.06))
    label.set_visible(True)


def make_animation(numbers):
    n = len(numbers)
    heights = bar_heights(numbers)
    frames = build_frames(record_steps(numbers), heights)

    fig_width, fig_height = 11.6, 6.3
    fig = plt.figure(figsize=(fig_width, fig_height), dpi=100, facecolor="white")
    fig.text(0.035, 0.925, "Insertion sort", fontsize=17,
             fontweight="bold", color=INK)
    fig.text(0.965, 0.93, "take the next card, slide it left until it fits",
             ha="right", fontsize=10.5, color=MUTED, style="italic")
    caption = fig.text(0.035, 0.85, "", fontsize=13.5, color=INK)

    # ---- upper left: the actual values in this snapshot ----
    fig.add_artist(FancyBboxPatch(
        (0.03, 0.686), 0.45, 0.133, transform=fig.transFigure,
        boxstyle="round,pad=0,rounding_size=0.012",
        facecolor="#f6f8fa", edgecolor="#d8dee4"))
    readout = fig.text(0.045, 0.806, "", va="top", linespacing=1.25,
                       fontsize=10.5, fontfamily="DejaVu Sans Mono", color=INK)

    # ---- left side: the bars ----
    box = [0.03, 0.15, 0.45, 0.52]
    ax = fig.add_axes(box)
    y0, y1 = -0.5, LIFT + 1.12
    ax.set(xlim=(-0.6, n - 0.4), ylim=(y0, y1))
    ax.axis("off")
    ax.plot([-0.5, n - 0.5], [0, 0], color="#e4e7eb", lw=1.5, zorder=0)
    for k in range(n):
        ax.text(k, -0.07, str(k), ha="center", va="top",
                fontsize=9 if n <= 10 else 7, color=MUTED)

    # keeps the rounded corners round even though the axes are stretched
    aspect = (box[2] * fig_width / (n + 0.2)) / (box[3] * fig_height / (y1 - y0))

    def card(**style):
        return ax.add_patch(FancyBboxPatch(
            (0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.05",
            mutation_aspect=aspect, **style))

    hole = card(linestyle=(0, (4, 3)), linewidth=1.6, zorder=1)
    bars = [card(linewidth=0, zorder=2) for _ in range(n)]
    labels = [ax.text(0, 0, show(v), ha="center", va="bottom", zorder=3,
                      fontsize=12 if n <= 10 else 9, fontweight="bold",
                      color=INK)
              for v in numbers]
    sorted_line, = ax.plot([], [], color=GREEN, lw=2)
    rest_line, = ax.plot([], [], color=GREY, lw=2)
    sorted_label = ax.text(0, 0, "sorted part", ha="center", va="top",
                           fontsize=10, fontweight="bold", color=INK)
    rest_label = ax.text(0, 0, "not sorted yet", ha="center", va="top",
                         fontsize=10, color=MUTED)

    # ---- right side: the code, with the running line highlighted ----
    cx = fig.add_axes([0.505, 0.15, 0.465, 0.64])
    cx.set(xlim=(0, 1), ylim=(0, 1))
    cx.axis("off")
    cx.add_patch(FancyBboxPatch((0, 0), 1, 1,
                                boxstyle="round,pad=0,rounding_size=0.025",
                                facecolor="#f6f8fa", edgecolor="#d8dee4",
                                zorder=0))
    cx.text(0.05, 0.93, "The Python code  ·  highlighted line = running now",
            fontsize=8.5, color=MUTED)
    highlight = cx.add_patch(FancyBboxPatch(
        (0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.015",
        facecolor="#ffe9a8", edgecolor="none", zorder=1))
    for k, line in enumerate(CODE):
        draw_code(cx, fig, line, line_y(k))
    cx.plot([0.05, 0.95], [0.165, 0.165], color="#d8dee4", lw=1)
    index_label = cx.text(0.05, 0.07, "", fontfamily="DejaVu Sans Mono",
                          fontsize=11.5, fontweight="bold", color=INK)

    fig.legend(
        handles=[Patch(color=GREEN, label="sorted part"),
                 Patch(color=GREY, label="not sorted yet"),
                 Patch(color=ORANGE, label="temp_value = the card in your hand"),
                 Patch(color=BLUE, label="card it's compared with"),
                 Patch(facecolor=(*to_rgb(ORANGE), 0.12), edgecolor=ORANGE,
                       linestyle="--", label="the gap")],
        loc="lower center", bbox_to_anchor=(0.5, 0.012), ncol=5,
        frameon=False, fontsize=9.5, handlelength=1.2, handleheight=1.0,
        columnspacing=1.5, labelcolor=INK)

    def draw(k):
        f = frames[k]
        s = f["step"]
        caption.set_text(s["caption"])
        values = (
            ("temp_value", s["temp_value"]),
            ("position", s["position"]),
            ("aList[position + 1]", s["value_after_position"]),
            ("aList[position]", s["value_at_position"]),
        )
        readings = [f"{label} = {'–' if value is None else value}"
                    for label, value in values]
        if s["position"] == -1:
            readings[-1] += " (skipped)"
        readout.set_text("\n".join(readings))
        for b in range(n):
            x, y = f["pos"][b]
            bars[b].set_bounds(x - BAR_W / 2, y, BAR_W, heights[b])
            bars[b].set_facecolor(f["color"][b])
            labels[b].set_position((x, y + heights[b] + 0.03))
        if f["hole"] is not None:
            hx, hh = f["hole"]
            hole.set_bounds(hx - BAR_W / 2, 0, BAR_W, hh)
        hole.set_facecolor((*to_rgb(ORANGE), 0.12 * f["hole_alpha"]))
        hole.set_edgecolor((*to_rgb(ORANGE), 0.9 * f["hole_alpha"]))
        b = f["boundary"]
        bracket(sorted_line, sorted_label, -0.4, b - 0.6)
        bracket(rest_line, rest_label, b - 0.4, n - 0.6)
        highlight.set_bounds(0.025, line_y(s["line"]) - 0.027, 0.95, 0.054)
        index = s["index"]
        index_label.set_text(f"index = {'–' if index is None else index}")

    anim = FuncAnimation(fig, draw, frames=len(frames),
                         interval=1000 / FPS, repeat_delay=1500)
    return fig, anim


def to_number(text):
    value = float(text)
    return int(value) if value.is_integer() else value


def main():
    args = sys.argv[1:]
    save_gif = "--gif" in args
    try:
        numbers = [to_number(a) for a in args if a != "--gif"] or NUMBERS
    except ValueError:
        sys.exit("Please give numbers only, e.g.:  "
                 "python insertion_sort_animation.py 7 3 9 2")

    print("insertion_sort() gives:", insertion_sort(list(numbers)))
    fig, anim = make_animation(numbers)
    if save_gif:
        print("Saving insertion_sort.gif (takes a little while)...")
        anim.save("insertion_sort.gif", writer=PillowWriter(fps=FPS))
        print("Saved insertion_sort.gif")
    else:
        pause_ax = fig.add_axes([0.235, 0.902, 0.095, 0.055])
        reset_ax = fig.add_axes([0.342, 0.902, 0.085, 0.055])
        pause_button = Button(pause_ax, "Pause", color="#f6f8fa",
                              hovercolor="#e4e7eb")
        reset_button = Button(reset_ax, "Reset", color="#f6f8fa",
                              hovercolor="#e4e7eb")
        pause_button.label.set_color(INK)
        reset_button.label.set_color(INK)
        paused = False

        def toggle_playback(_event):
            nonlocal paused
            if paused:
                anim.resume()
                pause_button.label.set_text("Pause")
            else:
                anim.pause()
                pause_button.label.set_text("Resume")
            paused = not paused
            fig.canvas.draw_idle()

        def reset_playback(_event):
            anim.pause()
            anim.frame_seq = anim.new_frame_seq()
            anim.event_source.interval = 1000 / FPS
            anim._init_draw()  # Show the first frame immediately, even when paused.
            fig.canvas.draw_idle()
            if not paused:
                anim.resume()

        pause_button.on_clicked(toggle_playback)
        reset_button.on_clicked(reset_playback)
        plt.show()


if __name__ == "__main__":
    main()
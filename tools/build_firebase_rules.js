#!/usr/bin/env node
/*
 * Builds the Firebase Realtime Database rules for WordSpan.
 *
 * WordSpan shares WordFlow's Firebase project, and a database has ONE
 * rules document. So this takes WordFlow's complete rules, adds a
 * /wordspan branch beside them, and writes the combined file:
 *
 *   node tools/build_firebase_rules.js [path/to/WordFlow/marketing/tools/firebase-rules.json]
 *
 * (default: ~/WordFlow/marketing/tools/firebase-rules.json)
 *
 * Writes tools/firebase-rules.json: the COMPLETE rules for both games.
 * Paste the whole file over everything in Firebase console > Realtime
 * Database > Rules and click Publish.
 *
 * Re-run and re-paste whenever NAME_BLOCK_STRONG changes in WordSpan's
 * index.html, or WordFlow's rules change. Pasting WordFlow's own rules
 * file on its own would switch WordSpan's stats and Top 10 off, so
 * always paste this combined file.
 */
const fs = require("fs");
const os = require("os");
const path = require("path");

const wordflowPath = process.argv[2] ||
  path.join(os.homedir(), "WordFlow/marketing/tools/firebase-rules.json");
const wordflow = JSON.parse(fs.readFileSync(wordflowPath, "utf8")).rules;
if (!wordflow || !wordflow.daily || !wordflow.scores || !wordflow.names) {
  throw new Error("That doesn't look like WordFlow's rules file: " + wordflowPath);
}

const html = fs.readFileSync(path.join(__dirname, "../index.html"), "utf8");
const m = html.match(/const NAME_BLOCK_STRONG = (\[[\s\S]*?\]);/);
if (!m) throw new Error("NAME_BLOCK_STRONG not found in index.html");
const strong = JSON.parse(m[1]);
if (!strong.every(w => /^[a-z]+$/.test(w))) throw new Error("blocklist entries must be lowercase letters");

// Same as letterPattern() in index.html: a doubled letter must stay
// doubled, every letter may repeat ("fuck" also catches "fuuuck").
const letterPattern = w => w.replace(/(.)\1*/g, run => run + "+");

// Mirror of nameProblem(): lowercase, digits read as letters, spaces
// dropped, then look for a blocked word anywhere.
const leet = [["0", "o"], ["1", "i"], ["3", "e"], ["4", "a"], ["5", "s"], ["7", "t"], ["8", "b"], ["9", "g"], [" ", ""]];
const flat = "newData.val().toLowerCase()" + leet.map(([a, b]) => `.replace('${a}', '${b}')`).join("");

const nameOk = [
  "newData.isString()",
  "newData.val().length >= 2",
  "newData.val().length <= 12",
  "newData.val().matches(/^[A-Za-z0-9][A-Za-z0-9 ]*[A-Za-z0-9]$/)",
  "!newData.val().contains('  ')",
  `!${flat}.matches(/^.*(${strong.map(letterPattern).join("|")}).*$/)`
].join(" && ");

const DATE = "$date.matches(/^20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/)";
const before = "(data.exists() ? data.val() : 0)";
const plusOne = `newData.isNumber() && newData.val() == ${before} + 1`;
const int = (lo, hi) => `newData.isNumber() && newData.val() % 1 === 0 && newData.val() >= ${lo} && newData.val() <= ${hi}`;

// Ceilings on what one run can report. Far above any real game (a
// strong run is 250 to 400 points), low enough to keep nonsense out.
const MAX_POINTS = 1200, MAX_WORDS = 120, MAX_WORD_LEN = 16;

const wordspan = {
  // Anonymous daily counters: each finisher adds 1 player and their points.
  daily: {
    ".read": true,
    $date: {
      players: { ".write": plusOne },
      points: { ".write": `newData.isNumber() && newData.val() >= ${before} && newData.val() <= ${before} + ${MAX_POINTS}` },
      $other: { ".validate": false }
    }
  },
  // Arrivals from the link on WordFlow's results screen.
  ref: {
    ".read": true,
    $date: {
      wordflow: { ".write": plusOne },
      $other: { ".validate": false }
    }
  },
  scores: {
    $date: {
      ".read": true,
      $uid: {
        // One score per player per day, written only by its owner.
        ".write": `auth != null && auth.uid === $uid && !data.exists() && ${DATE}`,
        ".validate": "newData.hasChildren(['p', 'c', 'w', 'at'])",
        p: { ".validate": int(0, MAX_POINTS) },      // points
        c: { ".validate": int(0, MAX_WORD_LEN) },    // longest crown word's length
        w: { ".validate": int(0, MAX_WORDS) },       // words found
        at: { ".validate": "newData.val() === now" },   // server clock only
        $other: { ".validate": false }
      }
    }
  },
  names: {
    $date: {
      ".read": true,
      $uid: {
        // Only the player who owns a score that day may name it.
        ".write": "auth != null && auth.uid === $uid && root.child('wordspan').child('scores').child($date).child($uid).exists()",
        ".validate": nameOk
      }
    }
  }
};

const out = path.join(__dirname, "firebase-rules.json");
fs.writeFileSync(out, JSON.stringify({ rules: Object.assign({}, wordflow, { wordspan }) }, null, 2) + "\n");
console.log("wrote " + out + " (WordFlow's rules + /wordspan)");

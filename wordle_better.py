import re
import copy
import math
from tqdm import tqdm
import time
import os

red = "\033[91m"
green = "\033[92m"
yellow = "\033[93m"
grey = "\033[90m"
default = "\033[0m"
block = "■"

enable_progress_bars = False
enable_progressive_guessing = False

# list of colors for each letter in the word
colors = [grey, grey, grey, grey, grey]

# color text example provided for you
word = grey + "t" + yellow + "a" + grey + "k" + green + "e" + green + "n" + default
# print(word)

###########################################################
###                    Program Start                    ###
###########################################################

# start by getting all words from both files and break it into lists

# create list of strings - this structure will store blocks, and then
#    be replaced each guess by the word that was guessed
block = [
    "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■",
    "■ ■ ■ ■ ■"
]
# print(block)

solution = "times"

# inDict = {}
# for i in solution:
#   inDict[i] = []

# for i in range(len(solution)):
#   inDict[solution[i]].append(i)

allowed_words = open('C:\\Users\\Sheeru\\Code_Projects\\Wordle_Solver2\\allowed_words.txt', 'r')
each_allowed_words = allowed_words.readlines()
for ind in range(len(each_allowed_words)):
  each_allowed_words[ind] = each_allowed_words[ind][:5]

possible_words = open('C:\\Users\\Sheeru\\Code_Projects\\Wordle_Solver2\\possible_words.txt', 'r')
each_possible_words = possible_words.readlines()
for ind in range(len(each_possible_words)):
  each_possible_words[ind] = each_possible_words[ind][:5]

word_freqs = open('C:\\Users\\Sheeru\\Code_Projects\\Wordle_Solver2\\words_freqs.csv', 'r')
each_freqs = word_freqs.readlines()
freq_lookup = {}
for wordAndFreq in each_freqs:
  freq_lookup[wordAndFreq[:5]] = float(wordAndFreq[6:-1])

def validGuess(guess):
  global each_allowed_words
  return guess in each_allowed_words


def color_guess(guess, solution):
  global green
  global yellow
  global grey
  readable_colors = ["n", "n", "n", "n", "n"]

  def createSolDictionary(solution):
    inDict = {}
    for i in solution:
      inDict[i] = []

    for i in range(len(solution)):
      inDict[solution[i]].append(i)

    return inDict

  inDictTemp = createSolDictionary(solution)

  indexesToAnalyze = ["yes", "yes", "yes", "yes", "yes"]

  # First pass, set all of the words that are green
  for i in range(len(guess)):
    if guess[i] in inDictTemp.keys():
      if i in inDictTemp[guess[i]]:
        inDictTemp[guess[i]].remove(i)
        colors[i] = green
        readable_colors[i] = "g"
        indexesToAnalyze[i] = "no"

  # Second pass, set all of the words that are yellow and grey
  for i in range(len(guess)):
    if indexesToAnalyze[i] == "yes":
      if guess[i] in inDictTemp.keys():
        if len(inDictTemp[guess[i]]) > 0:
          inDictTemp[guess[i]].pop()
          colors[i] = yellow
          readable_colors[i] = "y"
        else:
          colors[i] = grey
          readable_colors[i] = "n"
      else:
        colors[i] = grey
        readable_colors[i] = "n"

  colored_guess = colors[0] + guess[0] + " " + colors[1] + guess[
      1] + " " + colors[2] + guess[2] + " " + colors[3] + guess[
          3] + " " + colors[4] + guess[4] + default

  return [colored_guess, colors, "".join(readable_colors)]


# loop that will repeat for all 6 guesses or until guess is correct
guess_num = 0
while guess_num < 6:

  # get the user input, determine if it is valid.
  # use a loop to keep asking until they enter a valid guess.
  guess = input("Enter a guess: ")

  if not validGuess(guess):
    print("not a valid guess!")
    continue

  colored_guess = color_guess(guess, solution)[0]

  block[guess_num] = colored_guess
  print(("\n").join(block))

  if guess == solution:
    break
  guess_num += 1

opener = "crane"
print("Now it's the computer's turn! ")
print("Did you do better than the computer could have done?")
block = [
    "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■",
    "■ ■ ■ ■ ■"
]


def solve_worlde(opener, solution):

  reducable_words = each_allowed_words.copy()

  def create_bins(guess, allowed_words):
    bins = {}
    colors = ""
    for next_word in allowed_words:
      colors = color_guess(guess, next_word)[2]

      if colors in bins.keys():
        bins[colors] += 1
      else:
        bins[colors] = 1

    sort_bins = dict(sorted(bins.items(), key=lambda x: x[1], reverse=True))

    return sort_bins

  def probabilities(bins, total_num):
    for word in bins.keys():
      bins[word] = bins[word] / (total_num)

    return bins

  def information(bins):
    for word in bins.keys():
      bins[word] = math.log2(1 / bins[word])

    return bins

  def expected_information(i_bins, p_bins):
    eI = 0
    for word in p_bins:
      eI += p_bins[word] * i_bins[word]

    return eI

  def choose_best_guess(allowed_guesses):
    byExpectedInfo = {}
    bins = {}
    if enable_progress_bars and enable_progressive_guessing:
      print("calculating next guess...")
      for i in tqdm(range(int(len(allowed_guesses)))):
        possible_guess = allowed_guesses[i]
        # for possible_guess in allowed_guesses:
        bins = create_bins(possible_guess, allowed_guesses)
        probs = probabilities(bins, len(allowed_guesses))
        inf = information(probs)
        expectedInformation = expected_information(inf, probs)
        byExpectedInfo[possible_guess] = expectedInformation
    else:
      for possible_guess in allowed_guesses:
        bins = create_bins(possible_guess, allowed_guesses)
        probs = probabilities(bins, len(allowed_guesses))
        inf = information(probs)
        expectedInformation = expected_information(inf, probs)
        byExpectedInfo[possible_guess] = expectedInformation

    byExpectedInfo = sorted(byExpectedInfo.items(),
                            key=lambda x: x[1],
                            reverse=True)

    best_guess = byExpectedInfo[0][0]

    return [best_guess, byExpectedInfo]

  def siphon_words(list_of_words, colors, guess):
    new_list_of_words = list_of_words.copy()
    y_locs = [i for i in range(len(colors)) if colors[i] == "y"]
    y_vals = [guess[y_locs[i]] for i in range(len(y_locs))]
    greens = []
    greenvals = []
    greys = []
    for i in range(len(colors)):
      # Case 1 - that particular letter is green
      if colors[i] == "g":
        greens.append(i)
        greenvals.append(guess[i])
        for word in list_of_words:
          # Check to make sure the word includes the letter at that location,
          # if not remove from the list of possible words
          if (guess[i] != word[i]) and word in new_list_of_words:
            new_list_of_words.remove(word)
      elif colors[i] == "n":
        greys.append(guess[i])

    for word in list_of_words:
      for val in y_vals:
        if (word.count(val) < y_vals.count(val)) and word in new_list_of_words:
          new_list_of_words.remove(word)
        else:
          for i in range(len(y_vals)):
            val = y_vals[i]
            loc = y_locs[i]
            if (word[loc] == val) and word in new_list_of_words:
              new_list_of_words.remove(word)

    thresholds = {}
    for word in list_of_words:
      for grey in greys:
        thresholds[grey] = y_vals.count(grey) + greenvals.count(grey)
      for grey in greys:
        if word.count(grey) > thresholds[grey] and word in new_list_of_words:
          new_list_of_words.remove(word)

    return new_list_of_words

  guess_num = 0
  guesses = []
  coloring = []
  if enable_progressive_guessing:
    while guess_num < 6:
      if guess_num == 0:
        guess = opener
        print(f"Computer guesses.. {guess}")
      else:
        results = choose_best_guess(reducable_words)
        guess = results[0]
        print(f"Computer guesses.. {guess}")

      coloring = color_guess(guess, solution)
      colored_guess = coloring[0]

      block[guess_num] = colored_guess
      print(("\n").join(block))

      if guess == solution:
        break

      reducable_words = siphon_words(reducable_words, coloring[2], guess)

      guess_num += 1
  else:
    if enable_progress_bars:
      print("Calculating guesses...")
      for guess_num in tqdm(range(int(5))):
        if guess_num == 0:
          guess = opener
        else:
          results = choose_best_guess(reducable_words)
          guess = results[0]

        coloring = color_guess(guess, solution)
        colored_guess = coloring[0]

        block[guess_num] = colored_guess

        if guess == solution:
          break

        reducable_words = siphon_words(reducable_words, coloring[2], guess)

        guess_num += 1
    else:
      while guess_num < 6:
        if guess_num == 0:
          guess = opener
        else:
          results = choose_best_guess(reducable_words)
          guess = results[0]

        coloring = color_guess(guess, solution)
        colored_guess = coloring[0]

        block[guess_num] = colored_guess

        if guess == solution:
          break

        reducable_words = siphon_words(reducable_words, coloring[2], guess)

        guess_num += 1

    print("Here's how it did..")
    print(("\n").join(block))

    return guess_num


def solve_worlde_compact(opener, solution):

  reducable_words = each_allowed_words.copy()

  def create_bins(guess, allowed_words):
    bins = {}
    colors = ""
    for next_word in allowed_words:
      colors = color_guess(guess, next_word)[2]

      if colors in bins.keys():
        bins[colors] += 1
      else:
        bins[colors] = 1

    sort_bins = dict(sorted(bins.items(), key=lambda x: x[1], reverse=True))

    return sort_bins

  def probabilities(bins, total_num):
    for word in bins.keys():
      bins[word] = bins[word] / (total_num)

    return bins

  def information(bins):
    for word in bins.keys():
      bins[word] = math.log2(1 / bins[word])

    return bins

  def expected_information(i_bins, p_bins):
    eI = 0
    for word in p_bins:
      eI += p_bins[word] * i_bins[word]

    return eI
  
  def entropyToExpectedScore(ent):
    try:
      min_score = 2**(-ent) + 2 * (1 - 2**(-ent))
      return min_score + 1.5 * ent / 11.5
    except:
      print(ent)
  
  def expected_score(word_prob, curr_score, uncertainty):

    return word_prob*curr_score + (1-word_prob) * (curr_score + entropyToExpectedScore(uncertainty))

  def choose_best_guess(allowed_guesses, curr_score):
    curr_uncertainty = math.log2(len(allowed_guesses))
    byExpectedScore = {}
    byExpectedInfo = {}
    bins = {}
    for possible_guess in allowed_guesses:
      bins = create_bins(possible_guess, allowed_guesses)
      probs = probabilities(bins, len(allowed_guesses))
      inf = information(probs)
      expectedInformation = expected_information(inf, probs)
      expectedScore = expected_score(freq_lookup[possible_guess], curr_score, curr_uncertainty - expectedInformation)
      byExpectedScore[possible_guess] = expectedScore
      byExpectedInfo[possible_guess] = expectedInformation

    byExpectedInfo = sorted(byExpectedInfo.items(),
                            key=lambda x: x[1],
                            reverse=True)

    byExpectedScore = sorted(byExpectedScore.items(),
                            key=lambda x: x[1],
                            reverse=True)

    best_guess = byExpectedScore[0][0]

    return [best_guess, byExpectedScore]

  def siphon_words(list_of_words, colors, guess):
    new_list_of_words = list_of_words.copy()
    y_locs = [i for i in range(len(colors)) if colors[i] == "y"]
    y_vals = [guess[y_locs[i]] for i in range(len(y_locs))]
    greens = []
    greenvals = []
    greys = []
    for i in range(len(colors)):
      # Case 1 - that particular letter is green
      if colors[i] == "g":
        greens.append(i)
        greenvals.append(guess[i])
        for word in list_of_words:
          # Check to make sure the word includes the letter at that location,
          # if not remove from the list of possible words
          if (guess[i] != word[i]) and word in new_list_of_words:
            new_list_of_words.remove(word)
      elif colors[i] == "n":
        greys.append(guess[i])

    for word in list_of_words:
      for val in y_vals:
        if (word.count(val) < y_vals.count(val)) and word in new_list_of_words:
          new_list_of_words.remove(word)
        else:
          for i in range(len(y_vals)):
            val = y_vals[i]
            loc = y_locs[i]
            if (word[loc] == val) and word in new_list_of_words:
              new_list_of_words.remove(word)

    thresholds = {}
    for word in list_of_words:
      for grey in greys:
        thresholds[grey] = y_vals.count(grey) + greenvals.count(grey)
      for grey in greys:
        if word.count(grey) > thresholds[grey] and word in new_list_of_words:
          new_list_of_words.remove(word)

    return new_list_of_words

  guess_num = 0
  coloring = []
  guesses = []
  failed = True
  while True:
    if guess_num == 0:
      guess = opener
    else:
      results = choose_best_guess(reducable_words, guess_num + 1)
      guess = results[0]
    
    guesses.append(guess)

    coloring = color_guess(guess, solution)
    colored_guess = coloring[0]

    if guess_num < 6:
      block[guess_num] = colored_guess

    if guess == solution and guess_num < 6:
      failed = False
      break
    elif guess == solution:
      break

    reducable_words = siphon_words(reducable_words, coloring[2], guess)

    guess_num += 1
  
  if failed:
    block.append(red + f"(failed -> took {guess_num + 1} guesses)" + default)
  else:
    block.append("")

  return [guess_num + 1, failed, ("\n").join(block), guesses]


# solve_worlde(opener, solution)

print("A step further?")
print("How efficient is the computer? Let's throw every wordle word at it!")
time.sleep(1)

total = 0
total_all = 0
num_trials = 0
num_success = 0
failed_tot = 0
fails = []
dist = [0,0,0,0,0,0,0]

for i in tqdm(range(int(len(each_possible_words))), desc="Trying all wordle answers"):
  solution = each_possible_words[i]
  block = [
      "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■", "■ ■ ■ ■ ■",
      "■ ■ ■ ■ ■"
  ]
  results = solve_worlde_compact(opener, solution)
  failed = results[1]
  num_guesses_taken = results[0]
  num_trials += 1
  if not failed:
    total += num_guesses_taken
    total_all += num_guesses_taken
    num_success += 1
    dist[num_guesses_taken - 1] += 1
  else:
    total_all += num_guesses_taken
    failed_tot += 1
    fails.append(solution)
    while(len(dist) < num_guesses_taken):
      dist.append(0)
    dist[num_guesses_taken - 1] += 1
  
  def disp_dist(dist):
    sb = "["
    for i in range(len(dist)):
      num = dist[i]
      if i < 6:
        sb += green + str(num) + default + ", "
      else:
        sb += red + str(num) + default + ", "
    sb = sb[:-2] + "]" + default

    return sb

  os.system("cls")

  print(f"Score: {results[0]}")
  print(f"Answer: {solution}")
  print(f"Guesses: {results[3]}")
  print("")
  print(results[2])
  print("")
  print(f"Distribution: {disp_dist(dist)}")
  print(f"Average: {total/num_success}")
  print("")
  print(f"# Failures: {failed_tot}")
  print(f"Failures: {fails}")
  print(f"Average Including Failures: {total_all/num_trials}")
  print("")
  print("")

  # print(f"completed: {i+1}/{len(each_allowed_words)} | avg guesses: {total/num_success} | failed: {failed_tot}")
  

ncols = 20
nrows = 20
NMAX = 32
from copy import deepcopy
import sys
import random
import string
alphabet = string.ascii_uppercase
from .helpers import *



class generate_grid:
    def __init__(self, nrows, ncols, nattempts=10):
        self.nrows = nrows
        self.ncols = ncols
        self.nattempts = nattempts

    def squares_mask(self, grid):
        """A mask of overlapping squares to shape the grid."""
        a = int(0.38 * min(ncols, nrows))
        cy = nrows // 2
        cx = ncols // 2
        for irow in range(nrows):
            for icol in range(ncols):
                if a <= icol < ncols-a:
                    if irow < cy-a or irow > cy+a:
                        grid[irow][icol] = '*'
                if a <= irow < nrows-a:
                    if icol < cx-a or icol > cx+a:
                        grid[irow][icol] = '*'

    def make_grid(self):
        """Make the grid and apply a mask (locations a letter cannot be placed)."""
        grid = [[' ']*ncols for _ in range(nrows)]
        return grid

    def _make_wordsearch(self, nrows, ncols, wordlist, allowed_dirs, allow_backwards_words):
        """Attempt to make a word search with the given parameters."""
        word_db = []
        grid = self.make_grid()

        #print('grid:',grid)
        def fill_grid_randomly(grid):
            """Fill up the empty, unmasked positions with random letters."""
            for irow in range(nrows):
                for icol in range(ncols):
                    if grid[irow][icol] == ' ':
                        grid[irow][icol] = random.choice(alphabet)

        def remove_mask(grid):
            """Remove the mask, for text output, by replacing with whitespace."""
            for irow in range(nrows):
                for icol in range(ncols):
                    if grid[irow][icol] == '*':
                        grid[irow][icol] = ' '

        def isAllowed_dir():
            #allow_backwards_words = False
            new_allowed = []
            d = get_dir()
            for dir in d:
                if allow_backwards_words:
                    for allowed in allowed_dirs:
                        if allowed == dir:
                            if d[dir] not in new_allowed:
                                new_allowed.append(d[dir])

                else:
                    for allowed in allowed_dirs:
                        if allowed == dir:
                            if d[dir] not in new_allowed and d[dir][2] != 1:
                                new_allowed.append(d[dir])
            return new_allowed


        def test_candidate(irow, icol, dx, dy, word):
            """Test the candidate location (icol, irow) for word in orientation
               dx, dy)."""
            for j in range(len(word)):
                if grid[irow][icol] not in (' ', word[j]):
                    return False
                irow += dy
                icol += dx
            f = isAllowed_dir()
            return True

        def place_word(word):
            """Place word randomly in the grid and return True, if possible."""

            # Left, down, and the diagonals.
            dxdy_choices = [(0,1,0), (1,0,0), (1,1,0), (1,-1,0)]
            random.shuffle(dxdy_choices)
            all = isAllowed_dir()
            #print(allowed_dirs,all,len(allowed_dirs))
            for (dx, dy, dz) in dxdy_choices:
                if allow_backwards_words and random.choice([True, False]) and (dx, dy, 1) in all:
                        # If backwards words are allowed, simply reverse word.
                        word = word[::-1]
                        (dx, dy, dz) = (dx, dy, 1)

                # Work out the minimum and maximum column and row indexes, given
                # the word length.

                n = len(word)
                colmin = 0
                colmax = ncols - n if dx else ncols - 1
                rowmin = 0 if dy >= 0 else n - 1
                rowmax = nrows - n if dy >= 0 else nrows - 1
                if colmax - colmin < 0 or rowmax - rowmin < 0:
                    # No possible place for the word in this orientation.
                    continue
                # Build a list of candidate locations for the word.
                candidates = []
                for irow in range(rowmin, rowmax+1):
                    for icol in range(colmin, colmax+1):
                        if test_candidate(irow, icol, dx, dy, word):
                            candidates.append((irow, icol))
                # If we don't have any candidates, try the next orientation.
                if not candidates or (dx,dy,dz) not in all:
                    continue
                # Pick a random candidate location and place the word in this
                # orientation.
                loc = irow, icol = random.choice(candidates)
                for j in range(n):
                    grid[irow][icol] = word[j]
                    irow += dy
                    icol += dx
                # We're done: no need to try any more orientations.
                break
            else:
                # If we're here, it's because we tried all orientations but
                # couldn't find anywhere to place the word. Oh dear.
                return False
            #print(word, loc, (dx, dy, dz))
            word_db.append(_word(word,loc,(dx, dy, dz)))
            return True

        # Iterate over the word list and try to place each word (without spaces).
        for word in wordlist:
            word = word.replace(' ', '')
            if not place_word(word):
                # We failed to place word, so bail.
                return None, None, None

        # grid is a list of lists, so we need to deepcopy here for an independent
        # copy to keep as the solution (without random letters in unfilled spots).
        solution = deepcopy(grid)
        fill_grid_randomly(grid)

        return grid, solution, word_db

    def make_wordsearch(self, nrows, ncols, wordlist, allowed_dirs=['RIGHT_DOWN',
                                                                    'LEFT_UP',
                                                                    'DOWN',
                                                                    'UP',
                                                                    'RIGHT',
                                                                    'LEFT',
                                                                    'RIGHT_UP',
                                                                    'LEFT_DOWN'],allow_backwards_words=True):

        if max(len(word) for word in wordlist) > max(nrows, ncols):
            raise ValueError(f'Word list contains a word with too many letters. The maximum is {max(nrows, ncols)}')

        for i in range(self.nattempts):
            grid, solution, word_db = self._make_wordsearch(nrows, ncols, wordlist, allowed_dirs=allowed_dirs, allow_backwards_words=allow_backwards_words)
            if grid:
                #print('Fitted the words in {} attempt(s)'.format(i+1))
                return grid, solution, word_db
        #print('I failed to place all the words after {} attempts.'.format(self.nattempts))
        return None, None, None

    def show_grid_text(self, grid):
        """Output a text version of the filled grid wordsearch."""
        for irow in range(nrows):
            print(' '.join(grid[irow]))

    def show_wordlist_text(self,  wordlist):
        """Output a text version of the list of the words to find."""
        for word in wordlist:
            print(word)

    def show_wordsearch_text(self, grid):
        """Output the wordsearch grid and list of words to find."""
        self.show_grid_text(grid)
        print()

    def get_wordlist(self, wordlist_filename):
        """Read in the word list from wordlist_filename."""
        wordlist = []
        with open(wordlist_filename) as fi:
            for line in fi:
                # The word is upper-cased and comments and blank lines are ignored.
                line = line.strip().upper()
                if not line or line.startswith('#'):
                    continue
                wordlist.append(line)
        return wordlist

class _word:
    def __init__(self, _word, _loc, _dir):
        self._word = _word
        self._loc = _loc
        self._dir = _dir



if __name__ == '__main__':
    nrows, ncols = int(20), int(20)
    wordlist = ['BABOON', 'BADGER', 'BALINESE', 'BANDICOOT', 'BARB', 'BARN OWL', 'BARNACLE', 'BARRACUDA', 'BAT', 'BEAGLE', 'BEAR', 'BEAVER', 'BEETLE', 'BINTURONG', 'BIRD', 'BIRMAN', 'KONIJN', 'KIP', 'LOOOOOL', 'PAARDEN', 'STRONT', 'KUIKEN', 'PLUISJE']
    nattempts = 4000

    g = generate_grid(nrows, ncols, nattempts)
    grid, solution, word_db = g.make_wordsearch(nrows, ncols, wordlist, allow_backwards_words=True)

    if grid:
        g.show_wordsearch_text(grid)
        g.show_wordsearch_text(solution)

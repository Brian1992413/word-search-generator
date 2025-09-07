import random
from collections import defaultdict
from typing import List, Literal, NamedTuple, Tuple

from tabulate import tabulate

Grid = List[List[str]]
Direction = Literal["H", "V"]


class Coordinate(NamedTuple):
    x: int
    y: int
    direction: Direction


Active_Words = List[Tuple[str, Coordinate]]


class CrossWord:
    def __init__(self, width: int, height: int, words: List[str],DB: dict,attempts: int,left_todo:int,total_todo:int) -> None:
        self.width = width
        self.height = height
        self.words = words
        self.DB = DB
        # self.grid[x][y]
        self.grid: Grid = self.get_blank_board()
        self.ative_words: Active_Words = []
        self.fit_attempts = attempts
        try:
            percent = (left_todo/total_todo)*100
        except:
            pass


    def reset_board_state(self):
        self.board = self.get_blank_board()
        self.ative_words = []

    def get_blank_board(self):
        return [["" for col in range(self.width)] for row in range(self.height)]

    def creat_crossword_board(self, starting_row: int = 0, seed: int = 0):
        """
        Create board with no adjacent words
        """

        self.generate_board(starting_row, seed)

        # Create empty board
        while self.check_adjacent_cells():
            self.reset_board_state()
            self.generate_board(starting_row, seed)

        return self.grid

    def generate_board(self, starting_row: int = 0, seed: int = 0):
        """
        if seed is zero place first word at (starting_row,0) H
        else
        place word at random (starting_row,0) V
        """
        if seed == 0:
            # Place word manually at 0 horizontal
            seed_coord = Coordinate(starting_row, 0, "H")
            self.place_word(self.words[seed], seed_coord)
        else:
            seed_coord = Coordinate(starting_row, 0, "V")
            self.place_word(random.choice(self.words), seed_coord)

        # Attempt to fill rest of board
        coordinates = []
        for attempt in range(self.fit_attempts):
            for word in self.words:
                # only add if not already in the active word list
                if not self.is_active_word(word):
                    top_score = 0
                    best_coord = None

                    coordinates = self.suggest_coords(word)

                    # randomize
                    shuffle_list(coordinates)

                    if coordinates:
                        # get the best fit score from the list of possible valid coordinates
                        for coord in coordinates:
                            # get the best fit score from the list of possible valid coordinates
                            fit_score = self.check_fit_score(word, coord)

                            if fit_score > top_score:
                                top_score = fit_score
                                best_coord = coord

                    if top_score > 1:
                        # only place a word if it has a fitscore of 2 or higher
                        self.place_word(word, best_coord)  # type:ignore

    def place_word(self, word: str, coord: Coordinate):
        """
        Place word at Coordinate coord
        """
        placed = False
        x, y, direction = coord
        if direction == "V":
            if len(word) + x < self.height:
                for i, char in enumerate(word):
                    if i == 0:
                        char += f'_{self.DB[word][2]}'
                    self.grid[x + i][y] = char
                placed = True
        else:
            if len(word) + y < self.width:
                for i, char in enumerate(word):
                    if i == 0:
                        char += f'_{self.DB[word][2]}'
                    self.grid[x][y + i] = char
                placed = True

        if placed:
            placed_word = (word, Coordinate(x, y, direction))
            self.ative_words.append(placed_word)

    def suggest_coords(self, word: str) -> List[Coordinate]:
        """
        Once a postion is determined for any char in word, it fixes other characters positions
        given we know word orientation V or H and it fits there.

        This function tries to fit word in existing grid and return coordinates of starting coordinate of a word
        """

        word_len = len(word)
        coordinates = []

        for i in range(word_len):
            char = word[i]
            for x in range(self.height):
                for y in range(self.width):
                    # Letter match
                    if self.grid[x][y] == char:

                        if self.fit_in_dimension(i, x, word_len, "V"):

                            coordinates.append(Coordinate(x=x - i, y=y, direction="V"))

                        # fit horizontally ?
                        if self.fit_in_dimension(i, y, word_len, "H"):
                            coordinates.append(Coordinate(x=x, y=y - i, direction="H"))

        return coordinates

    def is_active_word(self, word: str) -> bool:
        """
        Is word already used
        """
        words = [w for w, _ in self.ative_words]
        return word in words

    def check_fit_score(self, word: str, coord: Coordinate) -> int:
        """
        Calculate score for word placement
        """
        # default is 1, 2+ has crosses, 0 is invalid due to collision
        fit_score = 1
        word_len = len(word)
        x, y, direction = coord

        for i in range(word_len):

            # if any collision fitscore ²= 0
            if not self.empty_space_precceding_after_word(word_len, i, coord, word):

                return 0

            boarder_cond = (
                x + i < self.height if direction == "V" else y + i < self.height
            )

            if boarder_cond:
                if self.check_cross_point(word, i, coord):
                    fit_score += 1
                elif not self.check_empty_cell(i, coord):
                    # letter doesn't match and it isn't empty so there is a collision
                    return 0
                else:
                    # verify that there aren't letters on either side of placement if it isn't a crosspoint
                    if not self.empty_space_sides_word(word_len, i, coord):
                        return 0
        return fit_score

    def empty_space_precceding_after_word(
        self, word_len: int, char_index: int, coord: Coordinate, word
    ) -> bool:
        """
        Word preceding and after must have one space

        coord is where word is placed
        """

        x, y, direction = coord

        if direction == "V":

            # check for empty space preceeding first character of word if not on edge
            if char_index == 0 and x > 0:
                # adjacent letter collision
                if self.grid[x - 1][y] != "":
                    return False
            # check for empty space after last character of word if not on edge
            elif char_index == word_len - 1 and x < self.height:
                if x + char_index + 1 < self.height:
                    if self.grid[x + char_index + 1][y] != "":
                        return False

        elif direction == "H":
            # check for empty space preceeding first character of word if not on edge
            if char_index == 0 and y > 0:
                # adjacent letter collision
                if self.grid[x][y - 1] != "":
                    return False
            # check for empty space after last character of word if not on edge
            elif char_index == word_len - 1 and y + char_index < self.width - 1:
                if self.grid[x][y + char_index + 1] != "":
                    return False

        return True

    def empty_space_sides_word(
        self, word_len: int, char_index: int, coord: Coordinate
    ) -> bool:
        """
         Else  '//verify that there aren't letters on either side of placement if it isn't a crosspoint

        Word preceding and after must have one space

        coord is where word is placed
        """

        x, y, direction = coord

        if direction == "V":

            if y < self.width - 1:
                # check right side if it isn't on the edge
                if self.grid[x + char_index][y + 1] != "":
                    return False

            if y > 0:
                # check left side if it isn't on the edge
                if self.grid[x + char_index][y - 1] != "":
                    return False

        elif direction == "H":

            if x < self.height:
                # check right side if it isn't on the edge
                if self.grid[x + 1][y + char_index] != "":
                    return False

            if x > 0:
                # check left side if it isn't on the edge
                if self.grid[x - 1][y + char_index] != "":
                    return False

        return True

    def check_cross_point(self, word: str, char_index: int, coord: Coordinate) -> bool:
        """
        Check for any cross point
        """
        x, y, direction = coord
        char = word[char_index]

        if direction == "V":
            if x + char_index < self.height:
                if self.grid[x + char_index][y] == char:
                    return True

        if direction == "H":
            if y + char_index < self.width:
                if self.grid[x][y + char_index] == char:
                    return True

        return False

    def check_empty_cell(self, char_index: int, coord: Coordinate) -> bool:
        """
        Cell is empty
        """
        x, y, direction = coord

        if direction == "V":
            if self.grid[x + char_index][y] == "":
                return True

        elif direction == "H":
            if self.grid[x][y + char_index] == "":
                return True

        return False

    def fit_in_dimension(
        self, char_index: int, x: int, word_len: int, direction: Direction
    ):
        """
        Will word fit in a dimension dim_size, whether it is vertical or horizontal
        Word will placed at (x) at char_index
        """
        dim_size = self.height if direction == "V" else self.width

        #
        if (x - char_index) >= 0 and (x + (word_len - char_index)) <= dim_size:
            return True

        return False

    def check_adjacent_cells(self) -> bool:
        """
        Are there any 4 adjacent cells
        """

        for i in range(1, self.height - 1):
            for j in range(1, self.width - 1):
                if self.check_adjacent_cell(i, j):
                    return True

        return False

    def check_adjacent_cell(self, x: int, y: int) -> bool:
        """
        No adjacent 4 cells for x, y
        """
        abs_delta = [-1, 1]
        for delta_y in abs_delta:
            if self.grid[x][y] != "" and self.grid[x][y + delta_y] != "":

                for delta_x in abs_delta:

                    if (
                        self.grid[x + delta_x][y] != ""
                        and self.grid[x + delta_x][y + delta_y] != ""
                    ):
                        return True

        return False

    def __repr__(self) -> str:


        board = ""
        for row in self.grid:
            board += "|".join(row) + "\n"

        return tabulate(self.grid)


def shuffle_list(coordinates: List[Coordinate]):
    """
    Shuffle list
    """
    return random.shuffle(coordinates)

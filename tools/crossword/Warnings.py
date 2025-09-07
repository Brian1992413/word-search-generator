from lib.helpers import *

class Warnings:
    def __init__(self):
        pass

    def warning(self,message):
        self.layout = [
            [
                sg.Text(message)
            ],
            [
                sg.Button('Ignore all',key='-ignore_all-'),
                sg.Button('Try again',key='-try_again-'),
                sg.Button('Create anyway',key='-create_anyway-')
            ]

        ]
        window = sg.Window('Warning', self.layout, size=(280, 80))

        d = None
        while True:
            event, values = window.read()
            d = event
            window.close()
            break
        return d



if __name__ == '__main__':
    w = Warnings('DarkAmber')
    w.launch()
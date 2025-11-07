class Colors:
    dark_grey=(26,31,40)
    green=(47,230,26)
    red=(232,18,18)
    orange=(226,116,17)
    yellow=(237,234,4)
    purple=(166,0,255)
    cyan=(21,204,209)
    blue=(13,64,216)
    white=(255,255,255)
    bg_color=(44,44,127)
    light_blue=(59,89,162)


    @classmethod
    def get_cell_colors(cls):
        return [cls.dark_grey,cls.green,cls.red,cls.orange,cls.yellow,cls.purple,cls.cyan,cls.blue]
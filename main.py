import pygame

# função para carregar os sprites dos personagens
def load_frames(path, count, size):
    sheet = pygame.image.load(path).convert_alpha()
    frames = []
    width, height = sheet.get_size()

    for i in range(count):
        x1 = i * width // count
        x2 = (i + 1) * width // count

        frame = sheet.subsurface((x1, 0, x2 - x1, height)).copy()

        # Encontra os limites dos pixels não transparentes
        bbox = frame.get_bounding_rect()

        if bbox.width and bbox.height:
            frame = frame.subsurface(bbox).copy()

        # Redimensiona proporcionalmente
        scale = min((size - 4) / frame.get_width(),
                    (size - 4) / frame.get_height())

        new_size = (
            max(1, int(frame.get_width() * scale)),
            max(1, int(frame.get_height() * scale))
        )

        frame = pygame.transform.scale(frame, new_size)

        canvas = pygame.Surface((size, size), pygame.SRCALPHA)
        canvas.blit(frame, ((size - new_size[0]) // 2,
                            (size - new_size[1]) // 2))

        frames.append(canvas)

    return frames
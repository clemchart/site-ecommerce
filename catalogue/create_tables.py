from app import Base, engine


def main():
    Base.metadata.create_all(bind=engine)
    print("[create_tables] Catalogue tables created or already exist")


if __name__ == '__main__':
    main()
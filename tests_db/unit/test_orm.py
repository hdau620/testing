from datetime import datetime

from sqlalchemy import text

from recipes.domainmodel.author import Author
from recipes.domainmodel.recipe import Recipe
from recipes.domainmodel.nutrition import Nutrition


def make_author():
    author = Author(1, 'Bob')
    return author


def make_nutrition() -> Nutrition:
    nutrition = Nutrition(
        id=1,
        calories=250.0,
        fat=10.0,
        saturated_fat=3.0,
        cholesterol=30.0,
        sodium=200.0,
        carbohydrates=30.0,
        fiber=5.0,
        sugar=12.0,
        protein=8.0
    )
    return nutrition


def make_recipe() -> Recipe:
    author = make_author()
    nutrition = make_nutrition()
    recipe = Recipe(5001, 'Test recipe 1', author, 0, 0,
                    datetime(2023, 1, 1), 'Test description', [], "",
                    ['1 cup'], ['flour'], 4.5, nutrition, '4',
                    '1 batch', ['Mix ingredients'])

    return recipe


def insert_recipe(empty_session, recipe):
    empty_session.execute(
        text(
            'INSERT INTO recipes (id, name, author_id, '
            'description, nutrition_id) VALUES '
            f'({recipe.id}, "{recipe.name}", {recipe.author.id}, '
            f'"{recipe.description}", {recipe.nutrition.id})'
        )
    )
    row = empty_session.execute(text('SELECT id FROM recipes ORDER BY id DESC LIMIT 1')).fetchone()
    return row[0]


# TODO: NOT a Test, but a function to insert the author directly into the database (bypassing the ORM)
def insert_author(empty_session):
    author = make_author()
    empty_session.execute(
        text(
            'INSERT INTO authors (id, name) VALUES '
            f'({author.id}, "{author.name}")'
        )
    )
    row = empty_session.execute(text('SELECT id FROM authors ORDER BY id DESC LIMIT 1')).fetchone()
    return row[0]


# TODO: Test that the ORM can read/load the author data correctly
def test_loading_of_authors(empty_session):
    expected_author = make_author()
    author_id = insert_author(empty_session)
    assert expected_author.name == empty_session.query(Author).one().name
    assert author_id == empty_session.query(Author).one().id

# TODO: that the ORM can write/save the author data correctly
def test_saving_of_author(empty_session):
    author = make_author()
    empty_session.add(author)
    empty_session.commit()

    rows = list(empty_session.execute(
        text('SELECT id, name FROM authors')))

    assert rows == [(
        author.id,
        author.name
    )]


# TODO: the one-to-many relationship between Author and Recipe
def test_author_recipe_relationship(empty_session):
    author = make_author()
    recipe1 = make_recipe()
    nutrition = Nutrition(
        id=2,
        calories=250.0,
        fat=10.0,
        saturated_fat=3.0,
        cholesterol=30.0,
        sodium=200.0,
        carbohydrates=30.0,
        fiber=5.0,
        sugar=12.0,
        protein=8.0
    )
    recipe2 = Recipe(5002, 'Test recipe 1', author, 0, 0,
                    datetime(2023, 1, 1), 'Test description', [], "",
                    ['1 cup'], ['flour'], 4.5, nutrition, '4',
                    '1 batch', ['Mix ingredients'])
    added_author = insert_author(empty_session)
    added_recipe_1 = insert_recipe(empty_session, recipe1)
    added_recipe_2 = insert_recipe(empty_session, recipe2)

    assert recipe1.author == empty_session.query(Recipe).all()[0].author
    assert recipe2.author == empty_session.query(Recipe).all()[1].author


def test_loading_of_recipe(empty_session):
    recipe = make_recipe()
    recipe_key = insert_recipe(empty_session, recipe)
    fetched_recipe = empty_session.query(Recipe).one()

    # Confirm the fetched recipe has the same recipe_id as expected
    assert recipe_key == fetched_recipe.id
    # Test the fetched recipe is identical to the recipe we created in advance
    assert recipe == fetched_recipe


def test_saving_of_recipe(empty_session):
    recipe = make_recipe()
    empty_session.add(recipe)
    empty_session.commit()

    rows = list(empty_session.execute(
        text('SELECT id, name, author_id, description, nutrition_id '
             'FROM recipes')))

    # Confirm all the recipe attributes were saved successfully including foreign keys
    assert rows == [(
        recipe.id,
        recipe.name,
        recipe.author.id,
        recipe.description,
        recipe.nutrition.id,
    )]
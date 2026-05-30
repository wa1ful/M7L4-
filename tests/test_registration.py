import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users, user_choice

@pytest.fixture(scope="module")
def setup_database():
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()

@pytest.fixture
def clean_db(setup_database, connection):
    cursor = connection.cursor()
    cursor.execute("DELETE FROM users")
    connection.commit()
    return connection

def test_create_db(setup_database, connection):
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists is not None

def test_add_new_user(setup_database, clean_db):
    result = add_user('testuser', 'testuser@example.com', 'password123')
    assert result == True
    cursor = clean_db.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user is not None
    assert user[0] == 'testuser'
    assert user[1] == 'testuser@example.com'
    assert user[2] == 'password123'

def test_add_duplicate_user(setup_database, clean_db):
    add_user('existinguser', 'existing@example.com', 'pass123')
    result = add_user('existinguser', 'new@example.com', 'newpass')
    assert result == False

def test_authenticate_success(setup_database, clean_db):
    add_user('authuser', 'auth@example.com', 'correctpass')
    result = authenticate_user('authuser', 'correctpass')
    assert result == True

def test_authenticate_wrong_password(setup_database, clean_db):
    add_user('wrongpassuser', 'wrong@example.com', 'realpass')
    result = authenticate_user('wrongpassuser', 'wrongpass')
    assert result == False

def test_authenticate_nonexistent_user(setup_database, clean_db):
    result = authenticate_user('ghostuser', 'anypass')
    assert result == False

def test_display_users(capsys, setup_database, clean_db):
    add_user('user1', 'user1@test.com', 'pass1')
    add_user('user2', 'user2@test.com', 'pass2')
    display_users()
    captured = capsys.readouterr()
    assert 'user1' in captured.out
    assert 'user2' in captured.out
    assert 'user1@test.com' in captured.out
    assert 'user2@test.com' in captured.out

def test_user_choice_valid(monkeypatch):
    monkeypatch.setattr('builtins.input', lambda _: '1')
    assert user_choice() == '1'
    monkeypatch.setattr('builtins.input', lambda _: '2')
    assert user_choice() == '2'

def test_user_choice_invalid(monkeypatch):
    monkeypatch.setattr('builtins.input', lambda _: '3')
    assert user_choice() == '3'
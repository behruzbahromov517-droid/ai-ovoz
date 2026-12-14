def test_project_files_exist():
    import os
    assert os.path.exists("bot/main.py")
    assert os.path.exists("docker-compose.yml")

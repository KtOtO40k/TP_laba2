import pytest
import json
import os
from unittest.mock import Mock, patch, mock_open
from main import PlayerBuilder, Player, CachedProfileProxy, ProfileDatabase, PlayerProfile
from laba5 import BuffHandler, BarrierHandler, InvulnerabilityHandler


# ТЕСТ 1: BUILDER


class TestPlayerBuilder:


    def test_builder_sets_name(self):
        builder = PlayerBuilder()
        test_name = "Тестовый Игрок"

        player = builder.set_name(test_name).build()
        assert player.name == test_name

    def test_builder_sets_health(self):

        builder = PlayerBuilder()
        test_health = 150
        player = builder.set_health(test_health).build()
        assert player.health == test_health

    def test_builder_sets_weapon(self):
        builder = PlayerBuilder()
        test_weapon = "Плазменная винтовка"
        player = builder.set_weapon(test_weapon).build()
        assert player.weapon == test_weapon

    def test_builder_sets_armor(self):
        builder = PlayerBuilder()
        test_armor = "Нано-броня"
        player = builder.set_armor(test_armor).build()
        assert player.armor == test_armor

    def test_builder_chain_methods(self):
        builder = PlayerBuilder()

        player = (builder
                  .set_name("Боец")
                  .set_health(200)
                  .set_weapon("Меч")
                  .set_armor("Кольчуга")
                  .build())

        assert player.name == "Боец"
        assert player.health == 200
        assert player.weapon == "Меч"
        assert player.armor == "Кольчуга"

    def test_builder_creates_different_players(self):

        builder1 = PlayerBuilder()
        builder2 = PlayerBuilder()

        player1 = builder1.set_name("Игрок 1").set_health(100).build()
        player2 = builder2.set_name("Игрок 2").set_health(200).build()

        assert player1 is not player2
        assert player1.name != player2.name
        assert player1.health != player2.health


# ТЕСТ 2: PROXY


class TestCachedProfileProxy:

    def test_proxy_caches_on_read(self, mocker):

        mock_database = mocker.Mock(spec=ProfileDatabase)

        test_name = "Тестовый Игрок"
        test_profile = PlayerProfile(test_name, 100)
        mock_database.get_profile.return_value = test_profile

        proxy = CachedProfileProxy()
        proxy.database = mock_database

        profile1 = proxy.get_profile(test_name)

        profile2 = proxy.get_profile(test_name)

        profile3 = proxy.get_profile(test_name)

        assert profile1.name == test_name
        assert profile2.name == test_name
        assert profile3.name == test_name

        mock_database.get_profile.assert_called_once_with(test_name)

    def test_proxy_updates_cache_on_write(self, mocker):

        mock_database = mocker.Mock(spec=ProfileDatabase)

        test_name = "Игрок"
        initial_score = 0
        updated_score = 500

        test_profile = PlayerProfile(test_name, initial_score)
        mock_database.get_profile.return_value = test_profile

        proxy = CachedProfileProxy()
        proxy.database = mock_database


        profile = proxy.get_profile(test_name)
        assert profile.score == initial_score


        proxy.update_score(test_name, updated_score)


        updated_profile = proxy.get_profile(test_name)


        assert updated_profile.score == updated_score


        mock_database.update_score.assert_called_once_with(test_name, updated_score)


        assert mock_database.get_profile.call_count == 1

    def test_proxy_handles_different_profiles(self, mocker):

        mock_database = mocker.Mock(spec=ProfileDatabase)

        # Создаём два разных профиля
        profile1 = PlayerProfile("Игрок1", 100)
        profile2 = PlayerProfile("Игрок2", 200)


        def get_profile_side_effect(name):
            if name == "Игрок1":
                return profile1
            elif name == "Игрок2":
                return profile2

        mock_database.get_profile.side_effect = get_profile_side_effect

        proxy = CachedProfileProxy()
        proxy.database = mock_database


        result1 = proxy.get_profile("Игрок1")
        result2 = proxy.get_profile("Игрок2")


        assert result1.name == "Игрок1"
        assert result1.score == 100
        assert result2.name == "Игрок2"
        assert result2.score == 200


        assert mock_database.get_profile.call_count == 2


# ТЕСТ 3: CHAIN OF RESPONSIBILITY


class TestChainOfResponsibility:


    def test_buff_handler_multiplies_damage(self):

        multiplier = 1.5
        handler = BuffHandler(multiplier)

        initial_damage = 100
        expected_damage = int(initial_damage * multiplier)  # 150

        result = handler.handle(initial_damage)

        assert result == expected_damage

    def test_barrier_handler_absorbs_damage(self):
        barrier_hp = 50
        handler = BarrierHandler(barrier_hp)

        damage1 = 30
        result1 = handler.handle(damage1)
        assert result1 == 0


        damage2 = 30
        result2 = handler.handle(damage2)
        expected_damage = damage2 - (barrier_hp - damage1)
        assert result2 == expected_damage

    def test_invulnerability_handler_blocks_all_damage(self):

        handler = InvulnerabilityHandler(active=True)

        damage = 9999
        result = handler.handle(damage)

        assert result == 0

    def test_invulnerability_inactive(self):

        handler = InvulnerabilityHandler(active=False)

        damage = 100
        result = handler.handle(damage)

        assert result == damage

    def test_chain_passes_through_handlers(self, mocker):

        buff = BuffHandler(2.0)
        barrier = BarrierHandler(50)
        invuln = InvulnerabilityHandler(active=False)


        buff.set_next(barrier).set_next(invuln)


        initial_damage = 100

        expected_damage = (initial_damage * 2) - 50

        result = buff.handle(initial_damage)

        assert result == expected_damage

    def test_chain_can_be_interrupted(self):

        buff = BuffHandler(2.0)
        invuln = InvulnerabilityHandler(active=True)
        barrier = BarrierHandler(50)

        buff.set_next(invuln).set_next(barrier)

        initial_damage = 100
        result = buff.handle(initial_damage)

        assert result == 0

    def test_set_next_returns_handler(self):

        handler1 = BuffHandler(1.5)
        handler2 = BarrierHandler(50)
        handler3 = InvulnerabilityHandler()


        returned = handler1.set_next(handler2)
        assert returned is handler2


        returned2 = returned.set_next(handler3)
        assert returned2 is handler3



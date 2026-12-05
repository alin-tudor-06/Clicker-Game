from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import Player, Upgrade


def process_passive_points(player):
    if player.passive_power <= 0:
        player.last_updated = timezone.now()
        player.save()
        return player

    now = timezone.now()
    time_diff = (now - player.last_updated).total_seconds()

    if time_diff >= 1:
        earned_points = int(time_diff * player.passive_power)
        player.score += earned_points

        seconds_consumed = earned_points / player.passive_power

        player.last_updated = player.last_updated + timedelta(seconds=seconds_consumed)
        player.save()

    return player


def index(request):
    player, created = Player.objects.get_or_create(id=1)
    process_passive_points(player)

    upgrades = Upgrade.objects.all()
    current_stage = (player.click_counter // 10) + 1
    if current_stage > 7:
        current_stage = 7

    return render(request, 'game/index.html', {
        'player': player,
        'upgrades': upgrades,
        'current_stage': current_stage
    })


def click(request):
    if request.method == 'POST':
        player = Player.objects.get(id=1)
        process_passive_points(player)

        player.score += player.click_power
        player.click_counter += 1

        bucket_reset = False
        bucket_reward = 0

        if player.click_counter >= 70:
            player.click_counter = 0

            bucket_reward = player.passive_power * 25
            player.score += bucket_reward

            bucket_reset = True

        player.save()

        current_stage = (player.click_counter // 10) + 1

        return JsonResponse({
            'status': 'success',
            'new_score': player.score,
            'new_stage': current_stage,
            'bucket_reset': bucket_reset,
            'bucket_reward': bucket_reward
        })
    return JsonResponse({'status': 'error'}, status=405)


def buy_upgrade(request, upgrade_id):
    if request.method == 'POST':
        player = Player.objects.get(id=1)
        process_passive_points(player)

        upgrade = Upgrade.objects.get(id=upgrade_id)
        current_cost = upgrade.get_current_cost()

        if player.score >= current_cost:
            player.score -= current_cost
            player.click_power += upgrade.click_increment
            player.passive_power += upgrade.passive_increment
            upgrade.level += 1

            player.save()
            upgrade.save()

            return JsonResponse({
                'status': 'success',
                'new_score': player.score,
                'new_power': player.click_power,
                'new_passive': player.passive_power,
                'new_cost': upgrade.get_current_cost(),
                'new_level': upgrade.level
            })
        else:
            return JsonResponse({'status': 'error', 'message': 'Nu ai destule puncte!'}, status=400)
    return JsonResponse({'status': 'error'}, status=405)


def passive_tick(request):
    if request.method == 'GET':
        player = Player.objects.get(id=1)
        process_passive_points(player)
        return JsonResponse({
            'status': 'success',
            'new_score': player.score
        })


def reset_game(request):
    if request.method == 'POST':
        Player.objects.filter(id=1).update(
            score=0,
            click_power=1,
            passive_power=0,
            click_counter=0,
            last_updated=timezone.now()
        )
        Upgrade.objects.all().update(level=0)

        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=405)